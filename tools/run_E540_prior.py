from pathlib import Path
import sys,math,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.segment_character_prior import Prior
p=load('data/metadata/E540_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E540_scoring_input_binding_v1.json')['bindings']);o=Path('results/E540/v1');assert not (o/'all_scores.json').exists();test=subprocess.run([sys.executable,'-m','unittest','tests.test_segment_character_prior'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(test.stderr,encoding='utf8');assert test.returncode==0 and 'Ran 9 tests' in test.stderr
prior=Prior(load('results/E522/v1/frozen_fitted_model.json'));rows=load(o/'frozen_scoring_inputs.json');scores=[]
for row in rows:
    assert set(row)=={'identity','segments'}
    for order in [0,2,5]:
        segments=[dict(line_index=s['line_index'],result=prior.score(s['text'],order)) for s in row['segments']];total=math.fsum(s['result']['log_probability'] for s in segments);events=sum(s['result']['events'] for s in segments);scores.append(dict(identity=row['identity'],order=order,segment_scores=segments,total_log_probability=total,total_events=events,mean_log_probability=total/events,unknown=sum(s['result']['unknown_occurrences'] for s in segments)))
dump(o/'all_scores.json',scores)
# Truth is consulted only after every candidate score is saved.
bridge=load(o/'audit_key_reading_bridge.json');truth=load('results/E498/v1/case_0.json')['input']['actual_observed_key'];actual=next(r['identity'] for r in bridge if r['key']==truth);old=load('results/E522/v1/all_scores.json');rankings=[];missing=[];equal_length=[]
for order in [0,2,5]:
    correct=next(r for r in scores if r['identity']==actual and r['order']==order);previous=next(r for r in old if r['identity']=='ORACLE_TRUTH' and r['order']==order);assert correct['total_events']==previous['total_events'] and math.isclose(correct['total_log_probability'],previous['total_log_probability'],abs_tol=1e-9)
    candidates=[r for r in scores if r['order']==order];wrong=[r for r in candidates if r['identity']!=actual];same=[r for r in wrong if r['total_events']==correct['total_events']]
    for field in ['total_log_probability','mean_log_probability']:
        best=max(r[field] for r in wrong);rankings.append(dict(order=order,field=field,actual_rank=1+sum(r[field]>correct[field]+1e-8 for r in wrong),actual_strictly_best=correct[field]>best+1e-8,actual_minus_best_wrong=correct[field]-best,best_wrong=[r['identity'] for r in wrong if abs(r[field]-best)<=1e-8]));missing.append(dict(order=order,field=field,raw_winners=[r['identity'] for r in wrong if abs(r[field]-best)<=1e-8],actual_present=False,calibrated_abstention=False));equal_length.append(dict(order=order,field=field,competitors=len(same),status='NOT_TESTABLE_NO_EQUAL_LENGTH_COMPETITOR' if not same else 'PASS' if all(correct[field]>r[field]+1e-8 for r in same) else 'FAIL'))
lengths={r['identity']:r['scored_events'] for r in bridge};minimum=min(lengths.values());gain=[]
by={(r['identity'],r['order']):r for r in scores}
for row in bridge:
    identity=row['identity'];gain.append(dict(identity=identity,actual_key=(identity==actual),scored_events=lengths[identity],key_CP_cost=row['key_CP_cost'],context_gain=by[identity,5]['total_log_probability']-by[identity,0]['total_log_probability']))
dump(o/'rankings.json',rankings);dump(o/'missing_answer_controls.json',missing);dump(o/'equal_length_controls.json',equal_length);dump(o/'length_and_context_gain_ledger.json',gain)
dump(o/'summary.json',dict(status='pass_execution_no_refit',candidate_keys=16,actual_identity=actual,rankings=rankings,P1='SUPPORTED' if all(r['actual_strictly_best'] for r in rankings if r['order']==5) else 'FAIL_ACTUAL_NOT_BEST_BOTH_ORDER5',P2=[r for r in equal_length if r['order']==5],length_best_identities=[i for i,n in lengths.items() if n==minimum],actual_alone_length_best=([i for i,n in lengths.items() if n==minimum]==[actual]),original_E522_oracle_parity=True,prior_refitted=False,not_native_or_key_posterior=True))
