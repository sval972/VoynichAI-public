"""One new scalar-frame pass per phase, fixed cross-leaf count calibration."""
import sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1160_io import *
from src.statistics import count_cohort_calibration as prod
from tools import E1160_oracle as other
from tools.audit_E1141 import near_tree

def run(audit=False):
    start=time.monotonic();reg=load(REG);check(reg['bindings']);assert reg['sources']==SOURCES;out='results/E1160/v1';phase='auditor' if audit else 'producer';module=other if audit else prod
    if audit:
        assert not (R/'results/E1160/audit.json').exists() and not (R/'results/E1160/original_audit_failure.json').exists();assert load(f'{out}/complete.json')['outcome']!='UNASSESSABLE_SUPPORT';check(load('results/E1160/production_output_freeze.json')['bindings'])
    else:(R/out).mkdir(parents=True,exist_ok=False)
    done=0;maxpoint=0.;readies=[];configs=[]
    def budget():assert time.monotonic()-start<300 and sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())<32*1024**2
    try:
        split=load('data/metadata/folio_split.json');frames={}
        for view in ('ZL_EVA','IT_EVA'):
            packet=source(out,phase,view,reg);groups,ready=project(packet,split,reg['fit_groups'],view);del packet;assert ready['groups']=={'ZL_EVA':43,'IT_EVA':45}[view] and ready['lines']=={'ZL_EVA':682,'IT_EVA':1575}[view];frames[view]=groups;readies.append(dict(configuration=view,**ready));path=f'{out}/{view}/count_summary_frame.json'
            if audit:near_tree(groups,load(path))
            else:write(path,groups)
        if audit:near_tree(readies,load(f'{out}/readiness.json'))
        else:write(f'{out}/readiness.json',readies)
        if not all(r['ready'] for r in readies):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,view in enumerate(('ZL_EVA','IT_EVA')):
                gs=frames[view];mus=reg['mu_by_view_fold'][view];point=module.score(gs,mus);b=module.bootstrap(gs,mus,1160000+vi);path=f'{out}/{view}/bootstrap.json'
                if audit:near_tree(b,load(path));saved=load(f'{out}/{view}/point.json');near_tree(point,saved);maxpoint=max(maxpoint,abs(point['pooled_bits_per_line']-saved['pooled_bits_per_line']))
                else:write(path,b);write(f'{out}/{view}/point.json',point)
                configs.append(dict(configuration=view,point=point,range=b['range']));done+=len(gs);budget();print(phase,view,'groups',done,round(time.monotonic()-start,2),flush=True)
            outcome=prod.decision(configs)
        summary=dict(outcome=outcome,configurations=configs,readiness=readies,no_newfit_or_spelling_input=True,conditional_crossvalidation_not_wholemanuscript_Bayes_factor=True);receipt=dict(outcome=outcome,groups=done,lines=sum(r['lines'] for r in readies),seconds=time.monotonic()-start,max_pooled_score_residual=maxpoint,source_passes_per_file_phase=1)
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1160/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget();write('results/E1160/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/out).rglob('*') if p.is_file()}))
        print('E1160auditPASS' if audit else 'E1160complete',outcome,flush=True)
    except BaseException as e:
        write('results/E1160/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,groups=done,unused_new_passes_retired=True));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
