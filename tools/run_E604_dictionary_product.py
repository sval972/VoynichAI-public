from pathlib import Path
import sys,gzip,json,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.dictionary_dag_code_decision import DictionaryDAGModel
p=load('data/metadata/E604_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E604_input_freeze.json')['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));check_guard('E604_DICTIONARY_PRODUCT_PREPARATION');out=Path('results/E604/v1');(out/'decision_batches').mkdir(exist_ok=False);models={m['model_id']:m for m in load('results/E598/v1/models.json')};start=time.monotonic();batch=[];paths=[];counts=collections.Counter();processed=0;current=None;compiler=None;compilations=[]
def flush():
    if not batch:return
    path=out/'decision_batches'/f'batch_{len(paths):04d}.jsonl.gz';savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(processed=processed,registered=279885,counts=dict(counts),compiled_models=len(compilations),seconds=time.monotonic()-start));print(dict(processed=processed,counts=dict(counts),seconds=time.monotonic()-start),flush=True)
with gzip.open('results/E598/v1/queries.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        remaining=p['max_seconds']-(time.monotonic()-start)
        if remaining<=0:break
        q=json.loads(line)
        if current!=q['model_id']:
            current=q['model_id'];compiler=DictionaryDAGModel(**models[current]['spec'],timeout_ms=p['timeout_ms'],resource_limit=p['resource_limit'],max_compile_seconds=min(p['max_compile_seconds'],remaining),max_product_states=p['max_product_states'],max_trie_nodes=p['max_trie_nodes']);compilations.append(dict(model_id=current,compilation=compiler.compilation(),literal_pool=compiler.pool))
        if time.monotonic()-start>=p['max_seconds']:break
        r=compiler.check(q['constraints']);batch.append(dict(query_id=q['query_id'],model_id=current,result=r));processed+=1;counts[r['status']]+=1
        if len(batch)>=1000:flush()
flush();savegz(out/'compilations.jsonl.gz',compilations);assert sum(s.stat().st_size for s in out.rglob('*') if s.is_file())<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if processed==279885 else 'TIME_CENSORED',processed=processed,registered=279885,counts=dict(counts),compiled_models=len(compilations),decision_batches=paths,seconds=time.monotonic()-start,no_prior_answers_parsed=True,no_native_inference=True))
