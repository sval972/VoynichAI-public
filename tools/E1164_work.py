"""New frozen standing-boundary transport; no fitting or feature selection."""
import sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1164_io import *
from src.statistics import prefix_count_separability as u
from src.statistics.prefix_count_transport import project
from tools.audit_E1141 import near_tree

def run(audit=False):
    start=time.monotonic();prep,app=authorize();out='results/E1164/v1';phase='auditor' if audit else 'producer'
    if audit:
        assert not (R/'results/E1164/audit.json').exists() and not (R/'results/E1164/original_audit_failure.json').exists()
        check(load('results/E1164/production_output_freeze.json')['bindings'])
    else:(R/out).mkdir(parents=True,exist_ok=False)
    frames={};support=[];configs=[];draws=0;metadata=0;spellings=0
    def budget():assert time.monotonic()-start<300 and sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())<32*1024**2,'Frozen phase/output cap'
    try:
        split=load('data/metadata/folio_split.json')
        write('data/metadata/E1164_preregistration.json',dict(status='FROZEN_NATIVE_ENTRY',preparation_sha256=sha(PREP),code_freeze_sha256=sha(CODE),model_freeze_sha256=sha(MODEL),application_sha256=sha(APPLICATION),before_protected_io=True)) if not audit else None
        for view in u.VIEWS:
            with read_pass(out,phase,view,prep,app) as source:
                frame=project(bounded(source),prep,split,audit)
            ps=u.pages(frame['rows']);s=u.readiness(ps);frames[view]=ps;support.append(dict(configuration=view,**s))
            frame.update(pages=ps,readiness=s);path=f'{out}/{view}/projected_frame.json.gz'
            if audit:near_tree(frame,gz(path))
            else:write(path,frame,True)
            metadata+=frame['occurrence_metadata_records'];spellings+=frame['spelling_records_decoded'];budget()
        if not all(s['ready'] for s in support):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,view in enumerate(u.VIEWS):
                result=u.reference(frames[view],1164000+vi,audit,budget);path=f'{out}/{view}/reference.json.gz'
                if audit:assert result==gz(path),'Exact projection/permutation/score replay'
                else:write(path,result,True)
                configs.append(dict(configuration=view,**result['properties'],p_two_sided=result['p_two_sided']));draws+=len(result['scores']);budget()
                print(phase,view,'r',result['properties']['r'],'rank',result['p_two_sided'],round(time.monotonic()-start,2),flush=True)
            outcome=u.decision(configs)
        summary=dict(outcome=outcome,configurations=configs,readiness=support,newfit=False,not_pristine=True,not_feature_design=True,word2_only_spelling_decode=True)
        receipt=dict(outcome=outcome,seconds=time.monotonic()-start,occurrence_metadata_records=metadata,word2_spelling_records=spellings,reference_draws=draws,new_protected_source_passes=2)
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1164/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget()
            write('results/E1164/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/out).rglob('*') if p.is_file()}))
        print('E1164auditPASS' if audit else 'E1164complete',outcome,flush=True)
    except BaseException as e:
        write('results/E1164/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,reference_draws=draws,unused_new_passes_retired=True));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
