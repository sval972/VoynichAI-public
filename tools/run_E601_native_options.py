from pathlib import Path
import sys,time,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.lazy_inverse_option_decision import decide_options
from src.statistics.positive_option_capacity_adapter import transport_options
p=load('data/metadata/E601_preregistration.json');verify_bindings(p['bindings']);freeze=load('data/metadata/E601_input_freeze.json');verify_bindings(freeze['bindings']);check_guard('E601_EXPANDED_NATIVE_INPUT_PREPARATION');out=Path('results/E601/v1');(out/'decisions').mkdir(exist_ok=False)
with gzip.open(out/'cases.jsonl.gz','rt',encoding='utf8') as f:cases={r['target_id']:r for r in (json.loads(line) for line in f)}
classes=load(out/'computation_classes.json')['classes'];start=time.monotonic();paths=[];counts=collections.Counter();halt=None
for signature,group in classes.items():
    remaining=p['max_seconds']-(time.monotonic()-start)
    if remaining<=0:break
    c=cases[group['representative_target_id']];original=c['original_spec'];aux=dict(original,atom_alphabet=c['auxiliary_alphabet']);r=decide_options(**aux,queries=c['positive_queries'],max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=min(p['max_question_seconds'],remaining));certificate=transport_options(r['witness'],aux,original,c['positive_queries']) if r['status']=='POSSIBLE' else None;record=dict(class_index=len(paths),canonical_signature=signature,representative_target_id=c['target_id'],kind=c['kind'],model_id=c['model_id'],auxiliary_result=r,original_certificate=certificate,original_domain=c['original_domain'],auxiliary_domain=c['auxiliary_domain'],old_keys_teacher_keys_and_prior_statuses_not_parsed_for_search=True);path=out/'decisions'/f'class_{len(paths):03d}.json';dump(path,record);paths.append(path.as_posix());counts[r['status']]+=1
    if any(cases[tid]['must_not_be_impossible'] for tid in group['members']) and r['status']=='IMPOSSIBLE':halt='KNOWN_COMPATIBLE_CONTROL_REJECTED';dump(out/'CORRECTNESS_HALT.json',dict(group=group,record=record))
    dump(out/'progress.json',dict(processed_classes=len(paths),registered_classes=len(classes),registered_targets=298,counts=dict(counts),current_kind=c['kind'],current_model=c['model_id'],seconds=time.monotonic()-start,halt=halt));print(dict(index=len(paths)-1,kind=c['kind'],model=c['model_id'],status=r['status'],seconds=time.monotonic()-start),flush=True)
    if halt:break
dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt else 'COMPLETE_EXECUTION' if len(paths)==len(classes) else 'TIME_CENSORED',halt=halt,processed_classes=len(paths),registered_classes=len(classes),registered_targets=298,counts=dict(counts),decision_paths=paths,seconds=time.monotonic()-start,no_language_or_translation_claim=True))
