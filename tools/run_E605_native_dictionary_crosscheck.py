from pathlib import Path
import sys,gzip,json,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.dictionary_dag_code_decision import DictionaryDAGModel
p=load('data/metadata/E605_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E605_input_freeze.json')['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));check_guard('E605_ORIGINAL_NATIVE_PREPARATION');out=Path('results/E605/v1');dec=out/'decisions';dec.mkdir(exist_ok=False);models={m['model_id']:m['spec'] for m in load(out/'models.json')};start=time.monotonic();counts=collections.Counter();paths=[];current=None;compiler=None;compile_rows=[];halt=None
with gzip.open(out/'questions.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        remaining=p['max_seconds']-(time.monotonic()-start)
        if remaining<=0:break
        q=json.loads(line)
        if current!=q['model_id']:
            current=q['model_id'];assert not q['positive_queries'];compiler=DictionaryDAGModel(**models[current],timeout_ms=p['timeout_ms'],resource_limit=p['resource_limit'],max_compile_seconds=min(p['max_compile_seconds'],remaining),max_product_states=p['max_product_states'],max_trie_nodes=p['max_trie_nodes']);compile_rows.append(dict(model_id=current,compilation=compiler.compilation(),literal_pool=compiler.pool));dump(out/'compilations.json',compile_rows)
        if time.monotonic()-start>=p['max_seconds']:break
        r=compiler.check(q['positive_queries']);path=dec/(q['question_id']+'.json');dump(path,dict(question_id=q['question_id'],model_id=current,result=r,original_alphabet_direct_check=True,prior_answers_and_teacher_keys_not_parsed=True));paths.append(path.as_posix());counts[r['status']]+=1;dump(out/'progress.json',dict(processed=len(paths),registered=512,counts=dict(counts),compiled_models=len(compile_rows),seconds=time.monotonic()-start))
        if r['status']=='IMPOSSIBLE' and any(ref['kind']=='KNOWN_SUPPLIED_WORDS' for ref in q['origin_refs']):halt='KNOWN_SUPPLIED_BECAME_IMPOSSIBLE';break
        if len(paths)%8==0:print(dict(processed=len(paths),counts=dict(counts),seconds=time.monotonic()-start),flush=True)
assert sum(s.stat().st_size for s in out.rglob('*') if s.is_file())<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==512 and not halt else 'HALTED' if halt else 'TIME_CENSORED',halt=halt,processed=len(paths),registered=512,counts=dict(counts),compiled_models=len(compile_rows),decision_paths=paths,seconds=time.monotonic()-start,no_prior_answers_parsed=True,no_alphabet_class_or_source_transport=True))
