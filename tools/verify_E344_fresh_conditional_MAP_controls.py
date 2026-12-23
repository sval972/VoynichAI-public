from pathlib import Path
from fractions import Fraction as F
from decimal import localcontext
from collections import Counter
from statistics import mean,median
from math import log,isfinite
from hashlib import sha256
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E344_conditional_MAP_control_spec import *
from tools.E338_independent_causal_reference import fit_reference
from tools.E344_independent_MAP_control_reference import replay,heuristic_rows,project,MAP_step_reference,objective_reference,word_evaluator,evaluate
T=time.perf_counter();reg=load('data/metadata/E344_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
R=Path('results/E344/v1');assert not (R/'validation.json').exists();assert load('results/E344/math_v1/validation.json')['qualification_pass'];s=load(R/'producer_summary.json');assert s['status']=='complete_ungraded'
frozen=load(R/'predictions_frozen.json');assert frozen['all24_world_predictions_frozen_before_role_grading'] and frozen['no_reserved_parameter_fit']
for p,h in frozen['hashes'].items():assert sha(p)==h,p
def dec(v):
 if isinstance(v,list) and len(v)==2 and all(isinstance(x,int) and not isinstance(x,bool) for x in v):return F(*v)
 if isinstance(v,list):return [dec(x) for x in v]
 if isinstance(v,dict):return {k:dec(x) for k,x in v.items()}
 return v
comparisons=0;maximum_numerical_error=0.0
def close(a,b,atol=5e-11,rtol=5e-10):
 global comparisons,maximum_numerical_error
 a=float(a);b=float(b);assert isfinite(a) and isfinite(b);e=abs(a-b);assert e<=max(atol,rtol*max(abs(a),abs(b))),(a,b,e);comparisons+=1;maximum_numerical_error=max(maximum_numerical_error,e)
def rows_close(a,b):
 assert set(a)==set(b)
 for r,values in a.items():
  assert set(values)==set(b[r])
  for k,q in values.items():close(q,b[r][k])
answers=dec(load(R/'audit_only_answers.json'));expected={(role,seed) for role in ROLES for seed in SEEDS[role]};assert len(answers)==24 and {(a['role'],a['seed']) for a in answers}==expected;index=load(R/'blind_index.json');assert {r['request_id'] for r in index}=={a['request_id'] for a in answers};graded=[];traces=0;updates=0;densities=0;rows_count=0;tolerated_negative=0
with localcontext() as context:
 context.prec=80
 for wi,answer in enumerate(answers):
  rid=answer['request_id'];assert rid==sha256(f'E344|{answer["role"]}|{answer["seed"]}'.encode()).hexdigest()[:24];initial,pairs,events=replay(answer['role'],answer['seed']);assert answer['initial']==initial and readgz(R/f'blind_{rid}.jsonl.gz')==pairs and dec(readgz(R/f'answers_{rid}.jsonl.gz'))==events;traces+=sum(len(e['trace']) for e in events)+len(initial['trace'])
  fit=tuple((r['previous'],r['target']) for r in pairs[:TRAIN_PAIRS]);ref=fit_reference(fit);params=heuristic_rows(ref);snapshot=dec(load(R/f'fit_{rid}.json'));assert snapshot['fit_pairs']==[list(v) for v in fit] and snapshot['heuristic_rows']==params and snapshot['no_reserved_parameter_fit'];rows_close(snapshot['numerical_initial_rows'],params);evaluators={'HEURISTIC':word_evaluator(params)}
  for estimator,w in (('STANDALONE_MAP',F(1)),('MIXTURE_MAP',FITTED_EDIT_WEIGHT)):
   snap=snapshot['MAP'][estimator];assert snap['fitting_weight']==float(w) and len(snap['history'])==16;numerical=snapshot['numerical_initial_rows']
   for i,h in enumerate(snap['history']):
    assert h['iteration']==i+1;new,before=MAP_step_reference(numerical,fit,w,ref);rows_close(h['rows'],new);after=objective_reference(h['rows'],fit,w,ref);close(h['objective_before'],before,5e-10,5e-11);close(h['objective_after'],after,5e-10,5e-11);assert h['change']==h['objective_after']-h['objective_before'] and h['tolerance']==1e-10*max(1,abs(h['objective_before'])) and h['change']>=-h['tolerance'];assert h['tolerated_negative_change']==(h['change']<0);tolerated_negative+=h['tolerated_negative_change'];numerical=h['rows'];updates+=1
    assert time.perf_counter()-T<=AUDIT_SECONDS
   assert snap['final_numerical_rows']==numerical;projected,receipt=project(numerical);assert snap['projected_rows']==projected and snap['projection_receipt']==receipt;evaluators[estimator]=word_evaluator(projected)
  predicted=[dec(r) for r in readgz(R/f'predictions_{rid}.jsonl.gz')];assert len(predicted)==256;sums=Counter();supported=known=novel=0
  for r,original in zip(predicted,pairs[TRAIN_PAIRS:]):
   assert r['pair_index']==original['pair_index'] and r['previous']==original['previous'] and r['target']==original['target'];support,probs=evaluate(ref,evaluators,r['previous'],r['target']);assert r['support']==support and r['word']==probs;bits={k:(log(q.denominator)-log(q.numerator))/log(2) for k,q in probs.items()}
   for k,v in bits.items():close(r['bits'][k],v,1e-10,0)
   sums.update(bits);supported+=support['matched'];known+=support['matched'] and support['previous_in_training_pool'];novel+=support['matched'] and not support['previous_in_training_pool'];densities+=len(probs);rows_count+=1
  score=load(R/f'score_{rid}.json');assert (score['supported_pairs'],score['known_supported_pairs'],score['novel_supported_pairs'],score['fallback_pairs'])==(supported,known,novel,256-supported)
  for k,v in score['mean_bits'].items():close(v,sums[k]/256,1e-10,0)
  for estimator in ESTIMATORS:
   for field,value in (('LOCAL_over_ENDING_bits',(sums['ENDING']-sums[estimator+'_LOCAL'])/256),('LOCAL_over_POOL_bits',(sums[estimator+'_POOL']-sums[estimator+'_LOCAL'])/256)):close(score['gains'][estimator][field],value,1e-10,0)
  gain=(sums['HEURISTIC_LOCAL']-sums['MIXTURE_MAP_LOCAL'])/256;close(score['MIXTURE_MAP_LOCAL_over_HEURISTIC_LOCAL_bits'],gain,1e-10,0);g=score['gains']['MIXTURE_MAP'];margins=[g['LOCAL_over_ENDING_bits']-.05,g['LOCAL_over_POOL_bits']-.05];ambiguous=any(abs(v)<=AMBIGUITY_TOLERANCE for v in margins);detection=None if ambiguous else all(v>0 for v in margins);graded.append(dict(**score,role=answer['role'],seed=answer['seed'],MIXTURE_MAP_joint_detection=detection,decision_near_margin_abstention=ambiguous))
  dump(R/'independent_progress.json',dict(worlds_checked=wi+1,MAP_updates_checked=updates,reserved_rows_checked=rows_count,seconds=time.perf_counter()-T));print(dict(worlds_checked=wi+1,MAP_updates_checked=updates),flush=True);assert time.perf_counter()-T<=AUDIT_SECONDS
assert (updates,rows_count,densities)==(768,6144,67584);counts={role:sum(r['MIXTURE_MAP_joint_detection'] is True for r in graded if r['role']==role) for role in ROLES};full_gains=[r['MIXTURE_MAP_LOCAL_over_HEURISTIC_LOCAL_bits'] for r in graded if r['role']=='FULL_WORD_EDIT'];primary_mean=mean(full_gains);primary_median=median(full_gains);primary_ambiguous=abs(primary_mean-.05)<=AMBIGUITY_TOLERANCE or abs(primary_median-.05)<=AMBIGUITY_TOLERANCE
gates=dict(source_math_and_independent_arithmetic=True,minimum_supported_pairs=all(r['supported_pairs']>=128 for r in graded),FULL_WORD_EDIT_joint_detection=counts['FULL_WORD_EDIT']==8,IID_ENDING_no_joint_detections=counts['IID']==0 and counts['ENDING_ONLY']==0 and all(not r['decision_near_margin_abstention'] for r in graded if r['role']!='FULL_WORD_EDIT'),heldout_fitting_adequacy_improvement=not primary_ambiguous and primary_mean>.05 and primary_median>.05);math_seconds=time.perf_counter()-T;dump(R/'graded_worlds.json',graded);prior=prior_checks();dump(R/'validation.json',dict(status='independent_audit_pass',scientific_joint_pass=all(gates.values()),gates=gates,worlds=24,generated_pairs=18432,generated_words=18456,trace_events=traces,MAP_fits=48,MAP_updates=updates,reserved_pairs=rows_count,exact_density_checks=densities,numerical_scalar_comparisons=comparisons,maximum_numerical_absolute_error_across_quantities=maximum_numerical_error,Decimal_precision=80,tolerated_negative_objective_changes=tolerated_negative,joint_detections_by_role=counts,primary_near_margin_abstention=primary_ambiguous,FULL_WORD_EDIT_MAP_LOCAL_over_HEURISTIC_mean_bits=primary_mean,FULL_WORD_EDIT_MAP_LOCAL_over_HEURISTIC_median_bits=primary_median,all_arms_worlds_fallback_and_failures_retained=True,no_population_specificity_native_or_copying_identification=True,shared_Decimal_forward_backward_math_disclosed=True,math_seconds=math_seconds,total_seconds=time.perf_counter()-T,prior_unique_hash_checks=len(prior)));print(dict(status='audited',scientific_joint_pass=all(gates.values()),gates=gates,detections=counts))
