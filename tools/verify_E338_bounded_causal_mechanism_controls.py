from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import sys,time,math
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E338_causal_mechanism_spec import *
from tools.E338_independent_causal_reference import replay,fit_reference,snapshot,probabilities
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E338/v1');reg=load('data/metadata/E338_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E338_bounded_causal_mechanism_v1');assert load(R/'fixtures.json')==dict(tests=10,failures=0,errors=0,pass_=True)
frozen=load(R/'predictions_frozen.json');assert frozen['all12_world_predictions_frozen_before_role_grading'] and frozen['no_reserved_parameter_fit']
for p,h in frozen['hashes'].items():assert sha(p)==h,p
answers=load(R/'audit_only_answers.json');index=load(R/'blind_index.json');assert len(answers)==len(index)==12 and len({r['seed'] for r in answers})==12
expected={sha256(f'E338|{role}|{seed}'.encode()).hexdigest()[:24]:(role,seed) for role in ROLES for seed in SEEDS[role]};assert {r['request_id'] for r in answers}==set(expected)=={r['request_id'] for r in index}
grades=defaultdict(list);rows=trace_events=0
for wi,answer in enumerate(answers):
 rid=answer['request_id'];role,seed=expected[rid];assert (answer['role'],answer['seed'])==(role,seed)
 initial,pairs,events=replay(role,seed);assert encode(initial)==answer['initial'];assert readgz(R/f'blind_{rid}.jsonl.gz')==pairs;assert readgz(R/f'answers_{rid}.jsonl.gz')==encode(events);trace_events+=len(initial['trace'])+sum(len(e['trace']) for e in events)
 fit=tuple((r['previous'],r['target']) for r in pairs[:TRAIN_PAIRS]);reserved=pairs[TRAIN_PAIRS:];m=fit_reference(fit);assert load(R/f'fit_{rid}.json')==encode(snapshot(m))
 predictions=readgz(R/f'predictions_{rid}.jsonl.gz');assert len(predictions)==RESERVED_PAIRS;sums=Counter();supported=known_supported=novel_supported=0
 for r,pred in zip(reserved,predictions):
  support,prob=probabilities(m,r['previous'],r['target']);bits={k:math.log2(p.denominator)-math.log2(p.numerator) for k,p in prob.items()}
  assert {k:v for k,v in pred.items() if k!='bits'}==encode(dict(pair_index=r['pair_index'],previous=r['previous'],target=r['target'],support=support,word=prob))
  assert all(abs(pred['bits'][k]-v)<=AMBIGUITY_TOLERANCE for k,v in bits.items())
  if not support['matched']:assert prob['LOCAL']==prob['POOL']==prob['ENDING']
  sums.update(bits);supported+=support['matched'];known_supported+=support['matched'] and support['previous_in_training_pool'];novel_supported+=support['matched'] and not support['previous_in_training_pool'];rows+=1
 summary=dict(request_id=rid,fit_pairs=TRAIN_PAIRS,reserved_pairs=RESERVED_PAIRS,supported_pairs=supported,known_supported_pairs=known_supported,novel_supported_pairs=novel_supported,fallback_pairs=RESERVED_PAIRS-supported,mean_bits={k:sums[k]/RESERVED_PAIRS for k in ('RAW','ENDING','EDIT','LOCAL','POOL')},LOCAL_over_ENDING_bits=(sums['ENDING']-sums['LOCAL'])/RESERVED_PAIRS,LOCAL_over_POOL_bits=(sums['POOL']-sums['LOCAL'])/RESERVED_PAIRS)
 producer=load(R/f'score_{rid}.json')
 for k,v in summary.items():
  if isinstance(v,float):assert abs(producer[k]-v)<=AMBIGUITY_TOLERANCE
  elif isinstance(v,dict):assert all(abs(producer[k][n]-x)<=AMBIGUITY_TOLERANCE for n,x in v.items())
  else:assert producer[k]==v
 summary['role']=role;summary['seed']=seed;summary['positive_detection']=summary['LOCAL_over_ENDING_bits']>DETECTION_MARGIN_BITS+AMBIGUITY_TOLERANCE and summary['LOCAL_over_POOL_bits']>DETECTION_MARGIN_BITS+AMBIGUITY_TOLERANCE;summary['pool_gain_detection']=summary['LOCAL_over_POOL_bits']>DETECTION_MARGIN_BITS+AMBIGUITY_TOLERANCE;summary['threshold_ambiguous']=abs(summary['LOCAL_over_POOL_bits']-DETECTION_MARGIN_BITS)<=AMBIGUITY_TOLERANCE or role=='FULL_WORD_EDIT' and abs(summary['LOCAL_over_ENDING_bits']-DETECTION_MARGIN_BITS)<=AMBIGUITY_TOLERANCE
 grades[role].append(summary);dump(R/'audit_progress.json',dict(worlds=wi+1,reserved_rows=rows,trace_events=trace_events,seconds=time.perf_counter()-T));print(dict(worlds_checked=wi+1,reserved_rows=rows),flush=True)
 if time.perf_counter()-T>AUDIT_SECONDS:dump(R/'audit_incomplete.json',dict(worlds=wi+1,reason='registered1800secondcap',gates_not_scored=True));sys.exit(2)
assert rows==3072;roles={}
for role,rr in grades.items():
 roles[role]=dict(worlds=len(rr),reserved_pairs=sum(r['reserved_pairs'] for r in rr),positive_detections=sum(r['positive_detection'] for r in rr),pool_gain_detections=sum(r['pool_gain_detection'] for r in rr),supported_worlds_ge128=sum(r['supported_pairs']>=128 for r in rr),supported_pairs=sum(r['supported_pairs'] for r in rr),known_supported_pairs=sum(r['known_supported_pairs'] for r in rr),novel_supported_pairs=sum(r['novel_supported_pairs'] for r in rr),fallback_pairs=sum(r['fallback_pairs'] for r in rr),equal_world_mean_bits={k:sum(r['mean_bits'][k] for r in rr)/4 for k in ('RAW','ENDING','EDIT','LOCAL','POOL')},mean_LOCAL_over_ENDING_bits=sum(r['LOCAL_over_ENDING_bits'] for r in rr)/4,mean_LOCAL_over_POOL_bits=sum(r['LOCAL_over_POOL_bits'] for r in rr)/4,threshold_ambiguous=any(r['threshold_ambiguous'] for r in rr))
positive=roles['FULL_WORD_EDIT'];numerical=time.perf_counter()-T;s=load(R/'producer_summary.json');support_ready=all(r['supported_worlds_ge128']>=3 for r in roles.values());ambiguous=any(r['threshold_ambiguous'] for r in roles.values())
pred=dict(all12_replays_fit_counts_3072_predictions_10_fixtures_exact=True,fullword_positive_ge3_worlds_and_mean_gt005_both=positive['positive_detections']>=3 and positive['mean_LOCAL_over_ENDING_bits']>DETECTION_MARGIN_BITS+AMBIGUITY_TOLERANCE and positive['mean_LOCAL_over_POOL_bits']>DETECTION_MARGIN_BITS+AMBIGUITY_TOLERANCE and not positive['threshold_ambiguous'],each_negative_le1_world_and_mean_le005=all(roles[r]['pool_gain_detections']<=1 and roles[r]['mean_LOCAL_over_POOL_bits']<=DETECTION_MARGIN_BITS-AMBIGUITY_TOLERANCE and not roles[r]['threshold_ambiguous'] for r in ('IID','ENDING_ONLY')),all_targets_retained_supported_ge3_worlds_shared_fallback=support_ready,operational_producer1200_independent1800_peak1GiB=s['operational'] and numerical<=AUDIT_SECONDS)
dump(R/'world_grades.json',dict(grades));dump(R/'grade_summary.json',roles);prior=prior_checks()
dump(R/'validation.json',dict(status='pass',predictions=pred,joint_mechanism_control_pass=all(pred.values()),support_ready=support_ready,threshold_ambiguous=ambiguous,worlds=12,fit_pairs=3072,reserved_pairs=3072,trace_events=trace_events,scientific_fixtures=10,independent_control_draw_replay_alignment_counts_backwards_edit_no_producer_probability_import=True,bit_summaries_binary64_tolerance=AMBIGUITY_TOLERANCE,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T))
print(dict(status='pass',scientific_gates=pred))
