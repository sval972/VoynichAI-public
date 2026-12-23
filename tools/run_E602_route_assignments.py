from pathlib import Path
import sys,time,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.lazy_inverse_option_decision import decide_options
from src.statistics.positive_option_capacity_adapter import transport_options
p=load('data/metadata/E602_preregistration.json');verify_bindings(p['bindings']);freeze=load('data/metadata/E602_input_freeze.json');verify_bindings(freeze['bindings']);check_guard('E602_ROUTE_ASSIGNMENT_INPUT_PREPARATION');out=Path('results/E602/v1');(out/'decisions').mkdir(exist_ok=False)
with gzip.open(out/'cases.jsonl.gz','rt',encoding='utf8') as f:cases={r['target_id']:r for r in (json.loads(line) for line in f)}
classes=load(out/'computation_classes.json')['classes'];start=time.monotonic();paths=[];counts=collections.Counter();halt=None
for sig,group in classes.items():
    remaining=p['max_seconds']-(time.monotonic()-start)
    if remaining<=0:break
    c=cases[group['representative_target_id']];s=c['original_spec'];aux=dict(s,atom_alphabet=c['auxiliary_alphabet']);r=decide_options(**aux,queries=c['positive_queries'],max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=min(p['max_question_seconds'],remaining));cert=transport_options(r['witness'],aux,s,c['positive_queries']) if r['status']=='POSSIBLE' else None;record=dict(class_index=len(paths),canonical_signature=sig,representative_target_id=c['target_id'],kind=c['kind'],proposal_id=c['proposal_id'],model_id=c['model_id'],auxiliary_result=r,original_certificate=cert,original_domain=c['original_domain'],auxiliary_domain=c['auxiliary_domain'],prior_keys_and_statuses_not_parsed_for_search=True);path=out/'decisions'/f'class_{len(paths):03d}.json';dump(path,record);paths.append(path.as_posix());counts[r['status']]+=1
    for tid in group['members']:
        member=cases[tid]
        if member['must_not_be_impossible'] and r['status']=='IMPOSSIBLE':halt='KNOWN_COMPATIBLE_QUESTION_REJECTED'
        if r['status'] in ['POSSIBLE','IMPOSSIBLE'] and any(q['old_status'] in ['POSSIBLE','IMPOSSIBLE'] and q['old_status']!=r['status'] for q in member['prior_comparisons']):halt='PRIOR_COMPLETED_PREDICATE_DISAGREEMENT'
    if halt:dump(out/'CORRECTNESS_HALT.json',dict(group=group,record=record,reason=halt))
    dump(out/'progress.json',dict(processed_classes=len(paths),registered_classes=len(classes),registered_targets=freeze['targets'],counts=dict(counts),kind=c['kind'],proposal=c['proposal_id'],model=c['model_id'],seconds=time.monotonic()-start,halt=halt));print(dict(index=len(paths)-1,proposal=c['proposal_id'],model=c['model_id'],status=r['status'],seconds=time.monotonic()-start),flush=True)
    if halt:break
dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt else 'COMPLETE_EXECUTION' if len(paths)==len(classes) else 'TIME_CENSORED',halt=halt,processed_classes=len(paths),registered_classes=len(classes),registered_targets=freeze['targets'],counts=dict(counts),decision_paths=paths,seconds=time.monotonic()-start,no_language_or_translation_claim=True))
