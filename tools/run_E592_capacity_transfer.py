from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.positive_encoder_alphabet_reduction import transport_witness
p=load('data/metadata/E592_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E592_input_freeze.json')['bindings']);check_guard('E592_CAPACITY_TRANSFER_INPUT_PREPARATION');out=Path('results/E592/v1');(out/'transfer_batches').mkdir(exist_ok=False);models={m['model_name']:m for m in load(out/'models.json')};source={}
for path in load('results/E588/v1/summary.json')['decision_batches']:
    for row in load(path):
        if row['query_id']<44805:source[row['query_id']]=row
assert len(source)==44805;started=time.monotonic();deadline=started+p['max_seconds'];records=[];paths=[];counts=collections.Counter();total=0
def save():
    global records
    if not records:return
    path=out/'transfer_batches'/f'batch_{len(paths):03d}.json';dump(path,records);paths.append(path.as_posix());records=[]
for q in load(out/'queries.json'):
    if time.monotonic()>=deadline:break
    origin=source[q['query_id']];assert origin['model_name']==q['source_model'];status=origin['result']['status'];assert status in ['POSSIBLE','IMPOSSIBLE'];m=models[q['source_model']];assert m['canonical_source']['payload']==m['canonical_target']['payload'];w=None
    if status=='POSSIBLE':w=transport_witness(origin['result']['witness'],m['source'],m['target'],q['source_constraints']);assert w['transported_queries']==q['target_constraints']
    records.append(dict(query_id=q['query_id'],model_name=q['source_model'],status=status,witness=w,source_answer_premise=dict(experiment='E588',query_id=q['query_id'],status=status),target_solver_run=False,proof='POSITIVE_EQUATION_CAPACITY_AND_OBSERVED_ATOM_BIJECTION'));counts[status]+=1;total+=1
    if len(records)==128:save();dump(out/'progress.json',dict(processed=total,registered=44805,counts=dict(counts),seconds=time.monotonic()-started));print(dict(processed=total,counts=dict(counts)),flush=True)
save();dump(out/'summary.json',dict(status='COMPLETE_TRANSFER' if total==44805 else 'TIME_CENSORED',processed=total,registered=44805,counts=dict(counts),transfer_batches=paths,seconds=time.monotonic()-started,source_answers_used_as_declared_proof_premises=True,no_new_native_inference=True))
