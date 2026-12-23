from pathlib import Path
import sys,math,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.segment_character_prior import Prior
from src.statistics.word_score_decomposition import decompose
p=load('data/metadata/E523_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E523/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_word_score_decomposition'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 6 tests' in q.stderr
prior=Prior(load('results/E522/v1/frozen_fitted_model.json'));rows=load('results/E522/v1/candidate_and_order_control_inputs.json')[:82];oracle=rows[80];scores={(r['identity'],r['order']):r for r in load('results/E522/v1/all_scores.json')};truth={};outputs=[]
for order in p['orders']:
 truth[order]={i:d for s in oracle['scoring_segments'] for i,d in zip(s['source_word_indices'],decompose(prior,s['words'],order))}
 assert len(truth[order])==714
for r in rows:
 assert time.monotonic()-start<p['maximum_seconds']
 for order in p['orders']:
  allocated={i:d for s in r['scoring_segments'] for i,d in zip(s['source_word_indices'],decompose(prior,s['words'],order))};differences=[];changed_values=[];unchanged_values=[]
  for i in sorted(truth[order]):
   a=truth[order][i];b=allocated[i];delta=a['log_probability']-b['log_probability'];changed=a['word']!=b['word'];(changed_values if changed else unchanged_values).append(delta)
   if changed or abs(delta)>1e-12:differences.append(dict(source_word_index=i,word_changed=changed,actual=a,candidate=b,actual_minus_candidate=delta))
  total=math.fsum(d['log_probability'] for d in allocated.values());expected=scores[r['identity'],order]['total_log_probability'];assert math.isclose(total,expected,abs_tol=1e-7);delta=math.fsum(changed_values+unchanged_values);expected_delta=scores['ORACLE_TRUTH',order]['total_log_probability']-expected;assert math.isclose(delta,expected_delta,abs_tol=1e-7)
  outputs.append(dict(identity=r['identity'],order=order,differing_slots=differences,changed_word_slots=sum(d['word_changed'] for d in differences),unchanged_context_spill_slots=sum(not d['word_changed'] for d in differences),changed_word_delta=math.fsum(changed_values),unchanged_word_delta=math.fsum(unchanged_values),actual_minus_candidate=delta,candidate_minus_actual_events=scores[r['identity'],order]['total_events']-scores['ORACLE_TRUTH',order]['total_events'],key_CP_cost=r['key_CP_cost']))
dump(o/'all_slot_decompositions.json',outputs);zero=[r['identity'] for r in outputs if r['order']==5 and r['identity']!='ORACLE_TRUTH' and r['candidate_minus_actual_events']==0];summary=dict(status='pass_execution',key_identities=82,orders=3,word_slot_allocations=82*3*714,differing_slot_rows=sum(len(r['differing_slots']) for r in outputs),equal_event_length_wrong_candidates=zero,exploratory_outcome_informed=True,original_scores_unchanged=True,body_seconds=time.monotonic()-start);dump(o/'summary.json',summary);print(summary,flush=True)
