from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.smt_inverse_strings import StringInverseModel
p=load('data/metadata/E584_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));out=Path('results/E584/v1');out.mkdir(parents=True,exist_ok=False);(out/'decision_batches').mkdir();(out/'base_smt2').mkdir();batch=[];paths=[];total=0;counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);started=time.monotonic();last_cursor=None
def save():
    global batch
    if not batch:return
    path=out/'decision_batches'/('batch_'+str(len(paths)).zfill(3)+'.json');dump(path,batch);paths.append(path.as_posix());batch=[]
for modelrow in load('results/E581/v1/models.json'):
    if time.monotonic()-started>=p['max_seconds']:break
    pack=load(modelrow['input_path']);spec=pack['model'];model=StringInverseModel(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],max_codeword_length=spec['max_codeword_length'],**p['solver_limits']);(out/'base_smt2'/(modelrow['model_name']+'.smt2')).write_text(model.base_smt2,encoding='utf8')
    for query in pack['queries']:
        if time.monotonic()-started>=p['max_seconds']:break
        result=model.check(query['constraints']);batch.append(dict(model_name=modelrow['model_name'],query_id=query['query_id'],result=result));total+=1;counts[result['status']]+=1;last_cursor=[modelrow['model_name'],query['query_id']]
        if len(batch)==64:save();dump(out/'progress.json',dict(queries=total,model=modelrow['model_name'],counts=counts,last_cursor=last_cursor,seconds=time.monotonic()-started));print(dict(queries=total,model=modelrow['model_name'],counts=counts,seconds=time.monotonic()-started),flush=True)
save();dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if total==12780 else 'TIME_CENSORED',queries=total,counts=counts,last_cursor=last_cursor,decision_batches=paths,base_models_exported=len(list((out/'base_smt2').iterdir())),seconds=time.monotonic()-started,no_prior_answers_or_actual_keys_loaded=True));print(load(out/'summary.json'))
