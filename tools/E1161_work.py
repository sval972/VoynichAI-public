"""Standing-authorized count-only transport; one protected source pass/phase."""
import sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1161_io import *
from src.statistics.shared_count_transport import project,readiness
from tools.E1135_oracle import project_independent
from src.statistics import count_mixture_cohort as prod
from tools import E1161_oracle as other
from tools.audit_E1141 import near_tree

def run(audit=False):
    start=time.monotonic();p,app=authorize();out='results/E1161/v1';phase='auditor' if audit else 'producer';module=other if audit else prod
    if audit:
        assert not (R/'results/E1161/audit.json').exists() and not (R/'results/E1161/original_audit_failure.json').exists();assert not load(f'{out}/complete.json')['outcome'].startswith('UNASSESSABLE');check(load('results/E1161/production_output_freeze.json')['bindings'])
    else:
        (R/out).mkdir(parents=True,exist_ok=False);write('data/metadata/E1161_preregistration.json',dict(preparation_sha256=sha(PREP),code_freeze_sha256=sha(CODE),model_freeze_sha256=sha(MODEL),standing_grant_sha256=sha(GRANT),authority_application_sha256=sha(APPLICATION),before_protected_read=True,source_passes_per_file_phase=1))
    readies=[];configs=[];frames={};done=0;maxpoint=0.;maxfactorial=0.;opened=[]
    def budget():assert time.monotonic()-start<900 and sum(x.stat().st_size for x in (R/out).rglob('*') if x.is_file())<32*1024**2,'Frozen phase/output cap'
    try:
        split=load('data/metadata/folio_split.json');mus=load(MODEL)['mu_by_view']
        for view in ('ZL_EVA','IT_EVA'):
            with read_pass(out,phase,view,p,app) as source:rows=(project_independent if audit else project)(bounded(source),p,split)
            opened.append(view);frames[view]=rows;ready=readiness(rows,p['groups']);ready['ready']=ready['ready'] and ready['nonempty_groups']==17;readies.append(dict(configuration=view,**ready));path=f'{out}/{view}/count_frame.json'
            if audit:near_tree(rows,load(path))
            else:write(path,rows)
            budget()
        if audit:near_tree(readies,load(f'{out}/readiness.json'))
        else:write(f'{out}/readiness.json',readies)
        if not all(r['ready'] for r in readies):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,view in enumerate(('ZL_EVA','IT_EVA')):
                gs=[]
                for group in p['groups']:
                    rs=[r for r in frames[view] if r['group']==group];z=dict(group=group,source_indices=[r['source_index'] for r in rs],**module.leaf(rs));path=f'{out}/{view}/group_{group}.json'
                    if audit:saved=load(path);near_tree(z,saved);maxfactorial=max(maxfactorial,abs(z['factorial_log_probability']-saved['factorial_log_probability']))
                    else:write(path,z)
                    gs.append(z);done+=1
                gs.sort(key=lambda g:g['group']);point=module.score(gs,mus[view]);b=module.bootstrap(gs,mus[view],1161000+vi,budget);path=f'{out}/{view}/bootstrap.json'
                if audit:near_tree(b,load(path));saved=load(f'{out}/{view}/point.json');near_tree(point,saved);maxpoint=max(maxpoint,abs(point['pooled_bits_per_line']-saved['pooled_bits_per_line']))
                else:write(path,b);write(f'{out}/{view}/point.json',point)
                configs.append(dict(configuration=view,point=point,range=b['range']));budget();print(phase,view,'groups',done,round(time.monotonic()-start,2),flush=True)
            outcome=prod.decision(configs)
        summary=dict(outcome=outcome,configurations=configs,readiness=readies,newfit=False,previously_used_VAL_not_pristine=True,spelling_fields_parsed_or_decoded=False,whole_leaf_count_marginals_match=True);receipt=dict(outcome=outcome,seconds=time.monotonic()-start,groups=done,lines=sum(len(x) for x in frames.values()),source_passes=opened,max_pooled_score_residual=maxpoint,max_factorial_log_residual=maxfactorial,all_unused_new_passes_retired=outcome.startswith('UNASSESSABLE'))
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1161/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget();write('results/E1161/production_output_freeze.json',dict(bindings={x.relative_to(R).as_posix():sha(x.relative_to(R)) for x in (R/out).rglob('*') if x.is_file()}))
        print('E1161auditPASS' if audit else 'E1161complete',outcome,flush=True)
    except BaseException as e:
        started=[v for v in ('ZL_EVA','IT_EVA') if (R/f'{out}/{phase}_{v}_source_started.json').exists()];write('results/E1161/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,groups=done,source_passes_started=started,all_unused_new_passes_retired=True));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
