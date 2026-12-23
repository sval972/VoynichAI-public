from pathlib import Path
import sys,gzip,json,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.finite_support_table_decision import decide_tables
for n in ['preregistration','input_freeze']:verify_bindings(load('data/metadata/E618_'+n+'.json')['bindings'])
check_guard('E618_TABLE_SOLVER_PREPARATION');p=load('data/metadata/E618_preregistration.json');out=Path('results/E618/v1');(out/'decision_batches').mkdir(exist_ok=False);start=time.monotonic();batch=[];paths=[];counts=collections.Counter();processed=0
def flush():
    if not batch:return
    path=out/'decision_batches'/('batch_'+str(len(paths)).zfill(4)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(processed=processed,registered=69792,counts=dict(counts),seconds=time.monotonic()-start));print(dict(processed=processed,counts=dict(counts),seconds=time.monotonic()-start),flush=True)
with gzip.open(out/'cases.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        remaining=p['max_seconds']-(time.monotonic()-start)
        if remaining<=0 or Path(p['stop_marker']).exists():break
        c=json.loads(line);r=decide_tables(**c['spec'],max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=min(p['question_seconds'],remaining));batch.append(dict(case_id=c['case_id'],result=r));counts[r['status']]+=1;processed+=1
        if len(batch)>=1000:flush()
flush();assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if processed==69792 else 'TIME_CENSORED',processed=processed,registered=69792,counts=dict(counts),decision_batches=paths,seconds=time.monotonic()-start,no_native_tables=True,no_teacher_file_parsed=True))
