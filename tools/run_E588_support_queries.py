from pathlib import Path
import sys,json,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.partial_support_code_decision import PartialSupportModel
p=load('data/metadata/E588_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E588_input_freeze.json')['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));check_guard('E588_PARTIAL_SUPPORT_INPUT_PREPARATION');out=Path('results/E588/v1');(out/'decision_batches').mkdir(exist_ok=False);specs={r['model_name']:r for r in load(out/'models.json')};started=time.monotonic();deadline=started+p['max_seconds'];batch=[];paths=[];counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);total=0;current=None;model=None;compiled=0;last_cursor=None
def save():
    global batch
    if not batch:return
    path=out/'decision_batches'/('batch_'+str(len(paths)).zfill(3)+'.json');dump(path,batch);paths.append(path.as_posix());batch=[]
with (out/'queries.jsonl').open(encoding='utf8') as stream,(out/'compilations.jsonl').open('w',encoding='utf8',newline='\n') as compiler:
    for line in stream:
        if time.monotonic()>=deadline:break
        q=json.loads(line)
        if q['model_name']!=current:
            current=q['model_name'];spec=specs[current]['spec'];remaining=deadline-time.monotonic()
            if remaining<=0:break
            model=PartialSupportModel(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],max_codeword_length=2,max_compile_seconds=min(30,remaining),**p['limits']);compiler.write(json.dumps(dict(model_name=current,compilation=model.compilation(),literal_pool=model.pool,base_smt2=model.base_smt2),ensure_ascii=False,separators=(',',':'))+'\n');compiler.flush();compiled+=1
        if time.monotonic()>=deadline:break
        result=model.check(q['constraints']);batch.append(dict(query_id=q['query_id'],model_name=current,result=result));total+=1;counts[result['status']]+=1;last_cursor=q['query_id']
        if len(batch)==128:save();dump(out/'progress.json',dict(queries=total,last_cursor=last_cursor,model=current,counts=counts,seconds=time.monotonic()-started));print(dict(queries=total,model=current,counts=counts,seconds=time.monotonic()-started),flush=True)
save();dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if total==91146 else 'TIME_CENSORED',queries=total,registered=91146,counts=counts,last_cursor=last_cursor,last_compiled_model=current,compiled_models=compiled,decision_batches=paths,seconds=time.monotonic()-started,no_prior_answers_loaded=True));print(dict(status=load(out/'summary.json')['status'],queries=total,counts=counts,seconds=time.monotonic()-started))
