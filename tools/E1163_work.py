"""Prospective page-conditional early word-length/count necessity test."""
import sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1163_io import *
from src.statistics import prefix_count_separability as u
from tools.audit_E1141 import near_tree

def run(audit=False):
    start=time.monotonic();reg=authorize();out='results/E1163/v1';phase='auditor' if audit else 'producer'
    if audit:
        assert not (R/'results/E1163/audit.json').exists() and not (R/'results/E1163/original_audit_failure.json').exists()
        check(load('results/E1163/production_output_freeze.json')['bindings'])
    else:(R/out).mkdir(parents=True,exist_ok=False)
    frames={};support=[];configs=[];draws=0
    def budget():assert time.monotonic()-start<300 and sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())<32*1024**2,'Frozen phase/storage cap'
    try:
        split=load('data/metadata/folio_split.json')
        for view in u.VIEWS:
            packet=source(out,phase,view,reg);rows=u.project(packet,split,reg['fit_groups'],view);del packet
            ps=u.pages(rows);s=u.readiness(ps);frames[view]=ps;support.append(dict(configuration=view,**s))
            obj=dict(rows=rows,pages=ps,readiness=s);path=f'{out}/{view}/projected_frame.json.gz'
            if audit:near_tree(obj,gz(path))
            else:write(path,obj,True)
            budget()
        if not all(s['ready'] for s in support):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,view in enumerate(u.VIEWS):
                result=u.reference(frames[view],1163000+vi,audit,budget);path=f'{out}/{view}/reference.json.gz'
                if audit:assert result==gz(path),'Exact all observed/reference scores and donor replay'
                else:write(path,result,True)
                configs.append(dict(configuration=view,**result['properties'],p_two_sided=result['p_two_sided']))
                draws+=len(result['scores']);budget();print(phase,view,'r',result['properties']['r'],'rank',result['p_two_sided'],round(time.monotonic()-start,2),flush=True)
            outcome=u.decision(configs)
        summary=dict(outcome=outcome,configurations=configs,readiness=support,newfit=False,conditional_exchangeability_reference=True,selected_TRAIN_only=True)
        receipt=dict(outcome=outcome,seconds=time.monotonic()-start,lines=sum(s['lines'] for s in support),reference_draws=draws,source_passes=2,exact_score_audit=audit)
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1163/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget()
            write('results/E1163/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/out).rglob('*') if p.is_file()}))
        print('E1163auditPASS' if audit else 'E1163complete',outcome,flush=True)
    except BaseException as e:
        write('results/E1163/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,reference_draws=draws,unused_new_passes_retired=True));raise
if __name__=='__main__':run(audit='--audit' in sys.argv)
