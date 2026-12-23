from pathlib import Path
import sys,json,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.smt_inverse_strings import StringInverseModel
p=load('data/metadata/E583_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E583_input_freeze.json')['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));check_guard('E583_SMT_QUERY_INPUT_PREPARATION');out=Path('results/E583/v1');(out/'decision_batches').mkdir(exist_ok=False);(out/'base_smt2').mkdir();specs=load('results/E570/v1/matrix_inputs.json');started=time.monotonic();batch=[];paths=[];total=0;counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);current=None;model=None;last_cursor=None
def save():
    global batch
    if not batch:return
    path=out/'decision_batches'/('batch_'+str(len(paths)).zfill(3)+'.json');dump(path,batch);paths.append(path.as_posix());batch=[]
with (out/'queries.jsonl').open(encoding='utf8') as stream:
    for line in stream:
        if time.monotonic()-started>=p['max_seconds']:break
        q=json.loads(line)
        if q['model']!=current:
            current=q['model'];spec=load(out/'demo_model.json') if current=='DEMO' else specs[current];model=StringInverseModel(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],max_codeword_length=2,**p['solver_limits']);(out/'base_smt2'/('model_'+str(current)+'.smt2')).write_text(model.base_smt2,encoding='utf8')
        result=model.check(q['constraints']);batch.append(dict(query_id=q['query_id'],model=current,result=result));total+=1;counts[result['status']]+=1;last_cursor=q['query_id']
        if len(batch)==64:save();dump(out/'progress.json',dict(queries=total,last_cursor=last_cursor,model=current,counts=counts,seconds=time.monotonic()-started));print(dict(queries=total,model=current,counts=counts,seconds=time.monotonic()-started),flush=True)
save();dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if total==44805 else 'TIME_CENSORED',queries=total,last_cursor=last_cursor,counts=counts,decision_batches=paths,base_models_exported=len(list((out/'base_smt2').iterdir())),seconds=time.monotonic()-started,no_prior_answers_loaded=True));print(load(out/'summary.json'))
