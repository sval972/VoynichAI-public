from pathlib import Path
import sys,time,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.lazy_inverse_option_decision import decide_options
p=load('data/metadata/E598_preregistration.json');verify_bindings(p['bindings']);freeze=load('data/metadata/E598_input_freeze.json');verify_bindings(freeze['bindings']);check_guard('E598_SOURCEFREE_OPTION_PREPARATION');out=Path('results/E598/v1');(out/'decision_batches').mkdir(exist_ok=False);models={m['model_id']:m['spec'] for m in load(out/'models.json')};start=time.monotonic();batch=[];paths=[];counts=collections.Counter();processed=0
def flush():
    if not batch:return
    path=out/'decision_batches'/f'batch_{len(paths):04d}.jsonl.gz';savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(processed=processed,registered=freeze['questions'],counts=dict(counts),seconds=time.monotonic()-start));print(dict(processed=processed,counts=dict(counts),seconds=time.monotonic()-start),flush=True)
with gzip.open(out/'queries.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        remaining=p['max_seconds']-(time.monotonic()-start)
        if remaining<=0:break
        q=json.loads(line);spec=models[q['model_id']];r=decide_options(**spec,queries=q['constraints'],max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=min(p['max_question_seconds'],remaining));batch.append(dict(query_id=q['query_id'],model_id=q['model_id'],result=r));counts[r['status']]+=1;processed+=1
        if len(batch)>=1000:flush()
flush();assert sum(s.stat().st_size for s in out.rglob('*') if s.is_file())<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if processed==freeze['questions'] else 'TIME_CENSORED',processed=processed,registered=freeze['questions'],counts=dict(counts),decision_batches=paths,seconds=time.monotonic()-start,no_native_or_language_inference=True))
