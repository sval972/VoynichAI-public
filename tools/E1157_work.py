"""Output-only scalar calibration test; no raw/protected reading or new fits."""
import sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1157_io import load,sha,write,gz,named,inventory,aggregate
from src.statistics.cohort_shape_calibration import score,bootstrap,decision
from tools.E1157_oracle import score as oracle_score,bootstrap as oracle_bootstrap
from tools.audit_E1141 import near_tree

def run(audit=False):
    start=time.monotonic();reg=load('data/metadata/E1157_preregistration.json');assert load('data/metadata/E1157_qualification.json')['feasible']
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    out='results/E1157/v1';configs=[];done=0;marginals=0;maxbaseline=0.;maxscore=0.
    if audit:
        assert not (R/'results/E1157/audit.json').exists() and not (R/'results/E1157/original_audit_failure.json').exists(),'No audit rerun/repair'
        assert load(f'{out}/complete.json')['outcome']!='UNASSESSABLE_SUPPORT'
        for p,h in load('results/E1157/production_output_freeze.json')['bindings'].items():assert sha(p)==h,p
    else:(R/out).mkdir(parents=True,exist_ok=False)
    def budget():assert time.monotonic()-start<300 and sum(x.stat().st_size for x in (R/out).rglob('*') if x.is_file())<32*1024**2
    try:
        manifest=load('results/E1155/manifest.json')['bindings'];modelmanifest=load('results/E1150/manifest.json')['bindings'];split=load('data/metadata/folio_split.json');fit=load('data/metadata/E1155_preregistration.json')['fit_groups'];sets={};readies=[]
        for view in ('ZL_EVA','IT_EVA'):
            parents,ready=inventory(view,manifest,split,fit);assert ready['groups']=={'ZL_EVA':43,'IT_EVA':45}[view] and ready['lines']=={'ZL_EVA':682,'IT_EVA':1575}[view];sets[view]=parents;readies.append(dict(configuration=view,**ready))
        if audit:near_tree(readies,load(f'{out}/readiness.json'))
        else:write(f'{out}/readiness.json',readies)
        if not all(r['ready'] for r in readies):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,view in enumerate(('ZL_EVA','IT_EVA')):
                priors={str(f):named(f'results/E1150/v1/{view}/fold{f}/kernels.json',modelmanifest)['prior_A'] for f in range(5)};groups,receipt=aggregate(sets[view],manifest,priors,view,audit);done+=receipt['lines'];marginals+=receipt['whole_leaf_marginal_checks'];maxbaseline=max(maxbaseline,receipt['max_original_GROUP_identity_residual']);path=f'{out}/{view}/scalar_leaf_frame.json.gz';frame=dict(groups=groups,priors=priors,receipt=receipt)
                if audit:near_tree(frame,gz(path))
                else:write(path,frame,True)
                point=(oracle_score if audit else score)(groups,priors);path=f'{out}/{view}/point.json'
                if audit:
                    saved=load(path);near_tree(point,saved);maxscore=max(maxscore,abs(point['pooled_bits_per_word']-saved['pooled_bits_per_word']))
                else:write(path,point)
                b=(oracle_bootstrap if audit else bootstrap)(groups,priors,1157000+vi);path=f'{out}/{view}/bootstrap.json'
                if audit:near_tree(b,load(path))
                else:write(path,b)
                configs.append(dict(configuration=view,point=point,range=b['range']));budget();print('audit' if audit else 'producer',view,done,round(time.monotonic()-start,2),flush=True)
            outcome=decision(configs)
        summary=dict(outcome=outcome,configurations=configs,no_newfit_or_classlabels=True,conditional_crossvalidation_score_not_whole_manuscript_Bayes_factor=True);receipt=dict(outcome=outcome,seconds=time.monotonic()-start,lines=done,whole_leaf_marginal_checks=marginals,max_original_GROUP_identity_residual=maxbaseline,max_pooled_score_residual=maxscore)
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1157/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget();write('results/E1157/production_output_freeze.json',dict(bindings={x.relative_to(R).as_posix():sha(x.relative_to(R)) for x in (R/out).rglob('*') if x.is_file()}))
        print('E1157auditPASS' if audit else 'E1157complete',outcome,flush=True)
    except BaseException as e:
        write('results/E1157/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,lines=done));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
