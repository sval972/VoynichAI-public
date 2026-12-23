from pathlib import Path
from fractions import Fraction as F
from decimal import localcontext
from collections import Counter
from statistics import mean
from math import log
from itertools import islice
import sys,time,json,gzip
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E345_natural_MAP_spec import *
from tools.E345_audit_helpers import dec,Comparator
from tools.E339_independent_causal_reference import fit_reference,snapshot,source_word
from tools.E345_independent_natural_MAP_reference import heuristic_rows,project,MAP_step_reference,word_evaluator,evaluate
from tools.E269_control_spec import encode
amend=load('data/metadata/E345_natural_snapshot_amendment_v3.json')
for p,h in amend['bindings'].items():assert sha(p)==h,p
T=time.perf_counter();reg=load('data/metadata/E345_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
R=Path('results/E345/v1');old=Path('results/E339/v1');assert not (R/'validation.json').exists();assert load('results/E345/math_v1/validation.json')['qualification_pass'];assert load(R/'producer_summary.json')['status']=='complete_ungraded';frozen=load(R/'predictions_frozen.json');assert frozen['all8_fold_predictions_frozen_before_new_aggregate_grading'] and frozen['no_held_group_parameter_fit']
for p,h in frozen['hashes'].items():assert sha(p)==h,p
prefixes={}
for lang in LANGUAGES:
 for gi,g in enumerate(GROUPS[lang]):
  with gzip.open(old/f'pairs_{lang}_{gi}.jsonl.gz','rt',encoding='utf-8') as f:prefixes[lang,gi]=[json.loads(line) for line in islice(f,256)]
C=Comparator();graded=[];updates=rows_count=densities=tolerated=old_density_matches=0
with localcontext() as context:
 context.prec=80
 for lang in LANGUAGES:
  for gi,g in enumerate(GROUPS[lang]):
   training=[r for oi in range(4) if oi!=gi for r in prefixes[lang,oi]];evaluation=prefixes[lang,gi][:128];assert readgz(old/f'fit_references_{lang}_{gi}.jsonl.gz')==training and readgz(R/f'fit_references_{lang}_{gi}.jsonl.gz')==training;pairs=tuple((r['previous'],r['target']) for r in training);ref=fit_reference(pairs);old_fit=dec(load(old/f'fit_{lang}_{gi}.json'));assert dec(encode(snapshot(ref)))==old_fit;params=heuristic_rows(ref);snap=dec(load(R/f'fit_{lang}_{gi}.json'));assert snap['fit_pairs']==[list(v) for v in pairs] and snap['heuristic_rows']==params and snap['no_held_group_parameter_fit'] and snap['old_snapshot_sha256']==sha(old/f'fit_{lang}_{gi}.json');C.tree(snap['numerical_initial_rows'],params);evaluators={'HEURISTIC':word_evaluator(params)}
   bg=lambda x,y:source_word(ref,x,y,True)
   for estimator,w in (('STANDALONE_MAP',F(1)),('MIXTURE_MAP',FITTED_EDIT_WEIGHT)):
    q=snap['MAP'][estimator];assert q['fitting_weight']==float(w) and len(q['history'])==16;numerical=snap['numerical_initial_rows']
    for i,h in enumerate(q['history']):
     assert h['iteration']==i+1;new,before=MAP_step_reference(numerical,pairs,w,bg);C.tree(h['rows'],new);after=MAP_step_reference(h['rows'],pairs,w,bg)[1];C.close(h['objective_before'],before,5e-10,5e-11);C.close(h['objective_after'],after,5e-10,5e-11);assert h['change']==h['objective_after']-h['objective_before'] and h['tolerance']==1e-10*max(1,abs(h['objective_before'])) and h['change']>=-h['tolerance'] and h['tolerated_negative_change']==(h['change']<0);tolerated+=h['tolerated_negative_change'];numerical=h['rows'];updates+=1;assert time.perf_counter()-T<=AUDIT_SECONDS
    assert q['final_numerical_rows']==numerical;pr,receipt=project(numerical);assert q['projected_rows']==pr and q['projection_receipt']==receipt;evaluators[estimator]=word_evaluator(pr)
   predicted=dec(readgz(R/f'predictions_{lang}_{gi}.jsonl.gz'));previous_predictions=dec(readgz(old/f'predictions_{lang}_{gi}.jsonl.gz'));assert len(predicted)==len(evaluation)==128;sums=Counter();supported=known=novel=0
   for r,original,old_r in zip(predicted,evaluation,previous_predictions):
    assert r['reference']==original==old_r['reference'];x,y=original['previous'],original['target'];support,probs=evaluate(ref,evaluators,x,y);assert r['support']==support==old_r['support'] and r['word']==probs;bits={k:(log(q.denominator)-log(q.numerator))/log(2) for k,q in probs.items()}
    for old_k,new_k in (('RAW','RAW'),('ENDING','ENDING'),('EDIT','HEURISTIC_EDIT'),('LOCAL','HEURISTIC_LOCAL'),('POOL','HEURISTIC_POOL')):assert old_r['word'][old_k]==probs[new_k];old_density_matches+=1
    for k,v in bits.items():C.close(r['bits'][k],v,1e-10,0)
    sums.update(bits);supported+=support['matched'];known+=support['matched'] and support['previous_in_training_pool'];novel+=support['matched'] and not support['previous_in_training_pool'];densities+=len(probs);rows_count+=1
   score=load(R/f'score_{lang}_{gi}.json');assert (score['language'],score['group'],score['group_index'],score['fit_pairs'],score['evaluation_pairs'])==(lang,g,gi,len(pairs),128);assert (score['supported_pairs'],score['known_supported_pairs'],score['novel_supported_pairs'],score['fallback_pairs'])==(supported,known,novel,128-supported)
   for k,v in score['mean_bits'].items():C.close(v,sums[k]/128,1e-10,0);C.close(score['total_bits'][k],sums[k],1e-8,0)
   for e in ESTIMATORS:
    for field,value in (('LOCAL_over_ENDING_bits',(sums['ENDING']-sums[e+'_LOCAL'])/128),('LOCAL_over_POOL_bits',(sums[e+'_POOL']-sums[e+'_LOCAL'])/128)):C.close(score['gains'][e][field],value,1e-10,0)
   gain=(sums['HEURISTIC_LOCAL']-sums['MIXTURE_MAP_LOCAL'])/128;C.close(score['MIXTURE_MAP_LOCAL_over_HEURISTIC_LOCAL_bits'],gain,1e-10,0);graded.append(score);dump(R/'independent_progress.json',dict(models_checked=len(graded),MAP_updates_checked=updates,evaluation_rows_checked=rows_count,seconds=time.perf_counter()-T));print(dict(models_checked=len(graded),MAP_updates_checked=updates),flush=True);assert time.perf_counter()-T<=AUDIT_SECONDS
aggregate={};bounds=[]
for lang in LANGUAGES:
 selected=[r for r in graded if r['language']==lang];n=sum(r['evaluation_pairs'] for r in selected);total={d:sum(r['total_bits'][d] for r in selected) for d in DENSITIES};means={d:total[d]/n for d in DENSITIES};equal={d:mean(r['mean_bits'][d] for r in selected) for d in DENSITIES};aggregate[lang]=dict(evaluation_pairs=n,supported_pairs=sum(r['supported_pairs'] for r in selected),known_supported_pairs=sum(r['known_supported_pairs'] for r in selected),novel_supported_pairs=sum(r['novel_supported_pairs'] for r in selected),fallback_pairs=sum(r['fallback_pairs'] for r in selected),pooled_mean_bits=means,equal_group_mean_bits=equal,weightings={})
 for weighting,loss in (('POOLED',means),('EQUAL_GROUP',equal)):
  gains={e:dict(LOCAL_over_ENDING_bits=loss['ENDING']-loss[e+'_LOCAL'],LOCAL_over_POOL_bits=loss[e+'_POOL']-loss[e+'_LOCAL']) for e in ESTIMATORS};primary=gains['MIXTURE_MAP']['LOCAL_over_POOL_bits'];ambiguous=abs(primary-MARGIN)<=AMBIGUITY_TOLERANCE;bounded=None if ambiguous else primary<MARGIN;joint=None if any(abs(gains['MIXTURE_MAP'][f]-MARGIN)<=AMBIGUITY_TOLERANCE for f in ('LOCAL_over_ENDING_bits','LOCAL_over_POOL_bits')) else all(v>MARGIN for v in gains['MIXTURE_MAP'].values());aggregate[lang]['weightings'][weighting]=dict(gains=gains,MIXTURE_MAP_LOCAL_over_HEURISTIC_LOCAL_bits=loss['HEURISTIC_LOCAL']-loss['MIXTURE_MAP_LOCAL'],pool_bound_pass=bounded,near_margin_abstention=ambiguous,MIXTURE_MAP_joint_margin_detection=joint);bounds.append(bounded)
assert (len(graded),updates,rows_count,densities,old_density_matches)==(8,256,1024,11264,5120)
gates=dict(mathematical_qualification=True,identical_sources_folds_settings_exposure=True,minimum_supported_pairs=all(r['supported_pairs']>=MIN_SUPPORTED_PAIRS for r in graded),independent_arithmetic_and_preservation=True,ordinary_language_pool_benefit_bound=all(v is True for v in bounds));math_seconds=time.perf_counter()-T;dump(R/'graded_folds.json',graded);dump(R/'aggregate.json',dict(sources=aggregate,all_arms_retained=True,source_FIT_crossvalidation_previously_exposed=True,ordinary_language_dependence_not_noncopying_truth=True));prior=prior_checks();dump(R/'validation.json',dict(status='independent_audit_pass',scientific_joint_pass=all(gates.values()),gates=gates,models=8,MAP_fits=16,MAP_updates=updates,evaluation_pairs=rows_count,exact_density_checks=densities,old_E339_density_identity_matches=old_density_matches,numerical_scalar_comparisons=C.n,maximum_numerical_absolute_error_across_quantities=C.maximum,Decimal_precision=80,tolerated_negative_objective_changes=tolerated,all_arms_groups_support_fallback_and_negative_results_retained=True,no_native_or_copying_identification=True,source_FIT_folds_exposed_not_fresh=True,shared_Decimal_forward_backward_mathematics_disclosed=True,math_seconds=math_seconds,total_seconds=time.perf_counter()-T,prior_unique_hash_checks=len(prior)));print(dict(status='audited',scientific_joint_pass=all(gates.values()),gates=gates))
