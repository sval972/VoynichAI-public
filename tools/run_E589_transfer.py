from pathlib import Path
import sys,time,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.partial_support_code_decision import PartialSupportModel
p=load('data/metadata/E589_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E589_input_freeze.json')['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));check_guard('E589_TRANSFER_INPUT_PREPARATION');out=Path('results/E589/v1');(out/'decision_batches').mkdir(exist_ok=False);models={r['model_name']:r for r in load(out/'models.json')};queries=load(out/'queries.json');cache={};batch=[];paths=[];counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);total=0;started=time.monotonic();deadline=started+p['max_seconds'];last_cursor=None
def save():
    global batch
    if not batch:return
    path=out/'decision_batches'/('batch_'+str(len(paths)).zfill(3)+'.json');dump(path,batch);paths.append(path.as_posix());batch=[]
with (out/'compilations.jsonl').open('w',encoding='utf8',newline='\n') as compiler:
    for q in queries:
        if time.monotonic()>=deadline:break
        name=q['model_name'];spec=models[name]['spec']
        if name not in cache:
            remaining=deadline-time.monotonic()
            if remaining<=0:break
            model=PartialSupportModel(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],max_codeword_length=spec['max_codeword_length'],max_compile_seconds=min(30,remaining),**p['limits']);cache[name]=model;compiler.write(json.dumps(dict(model_name=name,compilation=model.compilation(),literal_pool=model.pool,base_smt2=model.base_smt2),ensure_ascii=False,separators=(',',':'))+'\n');compiler.flush()
        if time.monotonic()>=deadline:break
        result=cache[name].check(q['constraints']);batch.append(dict(query_id=q['query_id'],model_name=name,result=result));total+=1;counts[result['status']]+=1;last_cursor=q['query_id']
        if len(batch)==32:save();dump(out/'progress.json',dict(queries=total,last_cursor=last_cursor,model=name,counts=counts,seconds=time.monotonic()-started));print(dict(queries=total,model=name,counts=counts,seconds=time.monotonic()-started),flush=True)
save();dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if total==14708 else 'TIME_CENSORED',queries=total,registered=14708,counts=counts,last_cursor=last_cursor,compiled_models=len(cache),decision_batches=paths,seconds=time.monotonic()-started,no_prior_outcomes_or_truth_parsed=True));print(dict(queries=total,counts=counts,seconds=time.monotonic()-started))
