from pathlib import Path
from datetime import datetime,timezone
import sys,time,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.codeword_decodability import remainder_decision,all_word_parses
from tools.E569_product_automaton_oracle import decide
from src.statistics.inverse_closed_wordtype_adapter import infer_wordtype_image
from src.statistics.unit_expansion_crib import solve_cribs
p=load('data/metadata/E569_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E569_solver_input_freeze.json')['bindings']);out=Path('results/E569/v1');assert not (out/'summary.json').exists();stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromNames(['tests.test_codeword_decodability','tests.test_inverse_closed_wordtype_adapter','tests.test_unit_expansion_dictionary_forward_v2','tests.test_unit_expansion_crib']);test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==37;start=time.monotonic();(out/'criterion_batches').mkdir();batch=[];batches=[];processed=0;disagreements=0;incomplete=0;UD=0;nonUD=0;max_product_states=0;max_witness=0
def save_batch():
    global batch
    if not batch:return
    target=out/'criterion_batches'/('batch_'+str(len(batches)).zfill(3)+'.json');dump(target,batch);batches.append(target.as_posix());batch=[]
for mask in p['masks']:
    if time.monotonic()-start>=p['maximum_seconds']:break
    words=[w for i,w in enumerate(p['binary_codeword_universe']) if mask>>i&1];a=remainder_decision(words,p['criterion_state_caps']['remainder']);b=decide(words,p['criterion_state_caps']['product']);complete=a['status']==b['status']=='COMPLETE';agree=complete and a['uniquely_decodable']==b['uniquely_decodable'];batch.append(dict(mask=mask,codewords=words,remainder=a,product_automaton=b,complete_agreement=agree));processed+=1;disagreements+=int(complete and not agree);incomplete+=int(not complete);UD+=int(agree and a['uniquely_decodable']);nonUD+=int(agree and not a['uniquely_decodable']);max_product_states=max(max_product_states,b['states']);max_witness=max(max_witness,len(b['collision']['text']) if b['collision'] else 0)
    if processed%p['checkpoint_every']==0:save_batch();dump(out/'criterion_progress.json',dict(processed=processed,expected=16383,disagreements=disagreements,incomplete=incomplete,seconds=time.monotonic()-start));print(dict(matrix_codebooks=processed,seconds=time.monotonic()-start),flush=True)
save_batch();qualified=processed==16383 and disagreements==incomplete==0;criterion=dict(status='COMPLETE' if processed==16383 else 'CENSORED',processed=processed,batches=batches,P2=qualified,disagreements=disagreements,incomplete=incomplete,uniquely_decodable=UD,nonuniquely_decodable=nonUD,max_product_states=max_product_states,max_collision_witness_length=max_witness);dump(out/'criterion_summary.json',criterion);rows=[]
if qualified:
    (out/'inverse_controls').mkdir()
    for row in load(out/'input_catalog.json'):
        if time.monotonic()-start>=p['maximum_seconds']:break
        inp=load(row['solver_input']);truth=load(row['generator_truth']);result=infer_wordtype_image(inp['plain_queries'],inp['observed_raw_wordtypes'],closed_plain_wordtypes=inp['closed_plain_wordtypes'],max_expansion=inp['max_expansion']);profiles=[];query_set={tuple(q) for q in inp['plain_queries']}
        for key in result['exact_wordtype_image_keys']:
            mapping=dict(key);readings=[]
            for text in inp['observed_raw_wordtypes']:
                parsed=all_word_parses(text,mapping);readings.append(dict(raw_word=text,all_codeword_parses=parsed,parses_in_closed_plain_wordtypes=[path for path in parsed['parses'] if tuple(path) in query_set]))
            profiles.append(dict(key=key,global_decodability=remainder_decision(list(mapping.values()),64),readings=readings))
        actual=truth['actual_key'];actual_included=actual in result['exact_wordtype_image_keys'];encoded_atoms=[[int(c) for c in text] for text in truth['raw_occurrences']];old=solve_cribs(encoded_atoms,truth['plain_words'],max_expansion=16,max_nodes=100000,max_solutions=256);certificate=[i for i,(a,b) in enumerate(zip(truth['raw_occurrences'],truth['plain_words'])) if len(a)>len(b)];pack=dict(identity=inp['identity'],inference=result,key_profiles=profiles,actual_key_included_if_complete=actual_included,old_nonempty_decoder_true_crib_result=old,old_model_minimum_length_contradiction_positions=certificate,no_native_or_semantic_truth=True);target=out/'inverse_controls'/(inp['identity']+'.json');dump(target,pack);rows.append(dict(identity=inp['identity'],status=result['status'],retained_keys=len(result['exact_wordtype_image_keys']),actual_included=actual_included,old_true_crib_complete_zero=old['status']=='COMPLETE' and not old['solutions'],result_path=target.as_posix()));print(rows[-1],flush=True)
all_six=len(rows)==6 and all(r['status']=='COMPLETE' and r['actual_included'] for r in rows);dump(out/'summary.json',dict(status='COMPLETE_REGISTERED_SCOPE' if qualified and len(rows)==6 else 'CENSORED_OR_QUALIFICATION_FAILED',P1='PASS_37_FIXTURES',P2=qualified,P3_pending_independent_oracle=all_six,P4=bool(rows) and all(r['old_true_crib_complete_zero'] for r in rows),inverse_presentations=rows,source_free_only=True,no_native_unit_language_or_reading_adoption=True,seconds=time.monotonic()-start));print(load(out/'summary.json'))
dump(out/'criterion_progress.json',dict(stage='COMPLETE_REGISTERED_MATRIX' if qualified else 'INCOMPLETE_OR_QUALIFICATION_FAILED',processed=processed,expected=16383,disagreements=disagreements,incomplete=incomplete,seconds=time.monotonic()-start))
