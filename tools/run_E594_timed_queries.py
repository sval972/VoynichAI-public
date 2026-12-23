from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.lazy_inverse_reading_decision_timed import decide
p=load('data/metadata/E594_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E594_input_freeze.json')['bindings']);check_guard('E594_TIMED_INPUT_PREPARATION');out=Path('results/E594/v1');(out/'decision_batches').mkdir(exist_ok=False);models={m['model_id']:m['spec'] for m in load(out/'models.json')};started=time.monotonic();deadline=started+p['max_seconds'];batch=[];paths=[];counts=collections.Counter();total=0
def save():
    global batch
    if not batch:return
    path=out/'decision_batches'/f'batch_{len(paths):03d}.json';dump(path,batch);paths.append(path.as_posix());batch=[]
for q in load(out/'queries.json'):
    remaining=deadline-time.monotonic()
    if remaining<=0:break
    spec=models[q['model']];r=decide(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],queries=q['constraints'],max_codeword_length=spec['max_codeword_length'],max_nodes=100000,max_states=100000,max_seconds=min(5,remaining));batch.append(dict(query_id=q['query_id'],model=q['model'],result=r));counts[r['status']]+=1;total+=1
    if len(batch)==128:save();dump(out/'progress.json',dict(processed=total,counts=dict(counts),seconds=time.monotonic()-started));print(dict(processed=total,counts=dict(counts)),flush=True)
save();dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if total==44805 else 'TIME_CENSORED',processed=total,registered=44805,counts=dict(counts),decision_batches=paths,seconds=time.monotonic()-started,no_prior_answers_read=True))
