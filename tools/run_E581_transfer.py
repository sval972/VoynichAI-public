from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.lazy_inverse_reading_decision import decide
p=load('data/metadata/E581_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E581_input_freeze.json')['bindings']);check_guard('E581_KNOWN_QUERY_INPUT_PREPARATION');out=Path('results/E581/v1');(out/'decision_batches').mkdir(exist_ok=False);started=time.monotonic();batch=[];paths=[];total=0;counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);nodes=0
def save():
    global batch
    if not batch:return
    path=out/'decision_batches'/('batch_'+str(len(paths)).zfill(3)+'.json');dump(path,batch);paths.append(path.as_posix());batch=[]
for row in load(out/'models.json'):
    pack=load(row['input_path']);spec=pack['model']
    for query in pack['queries']:
        if time.monotonic()-started>=p['max_seconds']:break
        result=decide(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],queries=query['constraints'],max_codeword_length=spec['max_codeword_length'],**p['bounds']);batch.append(dict(model_name=row['model_name'],query_id=query['query_id'],result=result));total+=1;counts[result['status']]+=1;nodes+=result['nodes']
        if len(batch)==64:save();dump(out/'progress.json',dict(queries=total,model=row['model_name'],counts=counts,seconds=time.monotonic()-started));print(dict(queries=total,model=row['model_name'],seconds=time.monotonic()-started),flush=True)
    if time.monotonic()-started>=p['max_seconds']:break
save();dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if total==12780 else 'TIME_CENSORED',queries=total,query_counts=counts,total_nodes=nodes,decision_batches=paths,seconds=time.monotonic()-started,no_prior_answer_actual_key_or_oracle_loaded=True));print(load(out/'summary.json'))
