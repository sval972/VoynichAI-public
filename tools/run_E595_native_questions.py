from pathlib import Path
import sys,time,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.lazy_inverse_reading_decision_timed import decide
from src.statistics.positive_encoder_alphabet_reduction import transport_witness
p=load('data/metadata/E595_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E595_input_freeze.json')['bindings']);check_guard('E595_NATIVE_QUESTION_PREPARATION');out=Path('results/E595/v1');(out/'decisions').mkdir(exist_ok=False);models={m['model_id']:m for m in load('results/E590/v1/models.json')};plans={r['model_id']:r for r in load('results/E592/v1/native_auxiliary_plan.json')};lexica=load('results/E590/v1/lexica.json');alphabets=load('results/E590/v1/alphabets.json');started=time.monotonic();deadline=started+p['max_seconds'];paths=[];counts=collections.Counter();halt=None
for q in load(out/'questions.json'):
    remaining=deadline-time.monotonic()
    if remaining<=0:break
    m=models[q['model_id']];identity=m['identity'];lex=lexica[identity['view']];original=dict(plaintext_words=lex['plaintext_words'],observed_occurrences=identity['observed_occurrences'],unit_inventory=lex['unit_inventory'],atom_alphabet=alphabets[identity['source']]['atom_alphabet'],max_codeword_length=identity['max_codeword_length']);aux=dict(original,atom_alphabet=plans[q['model_id']]['auxiliary_alphabet']);r=decide(aux['plaintext_words'],aux['observed_occurrences'],aux['unit_inventory'],aux['atom_alphabet'],queries=q['constraints'],max_codeword_length=aux['max_codeword_length'],max_nodes=100000,max_states=100000,max_seconds=min(15,remaining));certificate=transport_witness(r['witness'],aux,original,q['constraints']) if r['status']=='POSSIBLE' else None;record=dict(question_id=q['question_id'],kind=q['kind'],model_id=q['model_id'],auxiliary_result=r,original_certificate=certificate,original_domain=plans[q['model_id']]['original_domain'],auxiliary_domain=plans[q['model_id']]['auxiliary_domain'],source_keys_and_prior_answers_not_parsed_for_search=True)
    path=out/'decisions'/f'question_{q["question_id"]:03d}.json';dump(path,record);paths.append(path.as_posix());counts[r['status']]+=1
    if q['must_not_be_impossible'] and r['status']=='IMPOSSIBLE':halt='PROVED_COMPATIBLE_QUESTION_REJECTED';dump(out/'CORRECTNESS_HALT.json',dict(question=q,record=record))
    dump(out/'progress.json',dict(processed=len(paths),registered=118,question=q['question_id'],kind=q['kind'],model=q['model_id'],counts=dict(counts),seconds=time.monotonic()-started,halt=halt));print(dict(question=q['question_id'],kind=q['kind'],status=r['status'],seconds=time.monotonic()-started),flush=True)
    if halt:break
dump(out/'summary.json',dict(status='CORRECTNESS_HALT' if halt else 'COMPLETE_EXECUTION' if len(paths)==118 else 'TIME_CENSORED',halt=halt,processed=len(paths),registered=118,counts=dict(counts),decision_paths=paths,seconds=time.monotonic()-started,no_new_native_inputs=True,no_semantic_or_language_claim=True))
