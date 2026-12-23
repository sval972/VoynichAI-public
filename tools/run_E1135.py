"""Execute once ONLY with new scope-bound approval; prefix/count metadata only."""
import sys,time,gzip,json
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1135_io import authorize,begin_pass,load,sha,write,gzwrite,PREP,CODE,TRAIN,APPROVAL
from src.statistics.shared_count_transport import project,evaluate,readiness,summarize,VIEWS
def main():
    start=time.monotonic();prep,approval=authorize();out=R/'results/E1135/v1';out.mkdir(parents=True,exist_ok=False)
    write('data/metadata/E1135_preregistration.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_protected_source_open=True,preparation_sha256=sha(PREP),code_freeze_sha256=sha(CODE),train_freeze_sha256=sha(TRAIN),approval_sha256=sha(APPROVAL),projection=prep['projection'],groups=prep['groups'],pages=prep['pages']))
    write('results/E1135/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),count_only_transport=True,prior_validation_not_pristine=True))
    opened=[];projected={};split=load('data/metadata/folio_split.json')
    def budget():
        assert time.monotonic()-start<prep['phase_seconds'],'600secondphasecap';assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<prep['output_cap_bytes'],'32MiBcap'
    try:
        for view in VIEWS:
            path=f'results/E1111/v1/{view}/occurrences.jsonl.gz';begin_pass(out,'producer',view,True,path,prep['sources'][path]);opened.append(view)
            with gzip.open(R/path,'rb') as stream:rows=project(stream,prep,split)
            projected[view]=rows;gzwrite(f'results/E1135/v1/{view}_counts.json.gz',dict(configuration=view,original_derived_path=path,original_derived_sha256=prep['sources'][path],rows=rows));budget();print(view,'countprojection checkpointed',flush=True)
        ready=[dict(configuration=v,**readiness(projected[v],prep['groups'])) for v in VIEWS];write('results/E1135/v1/readiness.json',ready);configs=[]
        if not all(r['ready'] for r in ready):outcome='UNASSESSABLE_SUPPORT'
        else:
            models=load('results/shared_count_transport_preparation/TRAIN_models.json')['models']
            for vi,view in enumerate(VIEWS):
                groups=[];empty=[]
                for g in sorted(prep['groups']):
                    rs=[r for r in projected[view] if r['group']==g]
                    if not rs:empty.append(dict(group=g,status='NO_ELIGIBLE_LINES',n=0));continue
                    groups.append(dict(group=g,source_rows=rs,score=evaluate([r['word_count'] for r in rs],models[view]['mus'])))
                result=dict(configuration=view,analysis_role='validation',groups=groups,empty_groups=empty,summary=summarize(groups,1135000+vi));write(f'results/E1135/v1/{view}_summary.json',result);configs.append(result);budget()
            outcome='SHARED_COUNT_TRANSPORT_SUPPORTED' if all(c['summary']['passed'] for c in configs) else 'CRITERION_NOT_MET'
        write('results/E1135/v1/summary.json',dict(outcome=outcome,configurations=configs,count_only_not_spelling_probability=True,previously_used_VAL_not_pristine=True));write('results/E1135/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,producer_passes=len(opened)));budget()
        write('results/E1135/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1135complete',outcome,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        write('results/E1135/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,producer_passes_started=opened,seconds=time.monotonic()-start,all_remaining_new_passes_retired=True));raise
if __name__=='__main__':main()
