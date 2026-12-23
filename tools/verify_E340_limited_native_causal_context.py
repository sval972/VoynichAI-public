from pathlib import Path
from collections import Counter,defaultdict
import sys,time,math
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E340_native_causal_spec import *
from tools.E339_independent_causal_reference import fit_reference,snapshot,probabilities
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E340/v1');reg=load('data/metadata/E340_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E340_limited_native_causal_context_v1');assert load(R/'fixtures.json')==dict(tests=FIXTURES,failures=0,errors=0,pass_=True)
frozen=load(R/'predictions_frozen.json');assert frozen['all_predictions_frozen_before_aggregate_comparison'] and frozen['no_held_group_parameter_fit']
for p,h in frozen['hashes'].items():assert sha(p)==h,p
selected=readgz('results/E330/v1/selected_references.jsonl.gz');assert len(selected)==1959;split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];elig={r['group']:r for r in load('results/E329/v1/group_eligibility.json')};union=set(load('results/E329/v1/exclusion_union.json')['groups']);review=load('results/LR027/documentary_exposure_review_v2.json')
blocks=defaultdict(list);keys=set();indices=set();failure=None
for j,r in enumerate(selected):
 row=r['original_reference']['input_row'];g=r['group'];i=row['token_index'];w=row['token'];assert g in GROUPS and r['view'] in VIEWS and split[g]['split']=='train' and r['original_development_fold']==folds[g] and elig[g]['eligible_train'] and g not in union and g not in review['manual_group_inventory'];assert r['role']==('FIRST' if i==0 else 'OTHER')
 if failure is not None:continue
 if row['folio_group']!=g:failure='registered witness/group required'
 elif type(i)!=int or i<0:failure='nonnegative original token index required'
 elif not w or len(w)>4096 or set(w)-set('abcdefghijklmnopqrstuvwxyz'):failure='unchanged strict ASCII26 token required'
 elif not row['page'] or not row['locus_id']:failure='original page and locus required'
 else:
  key=(r['view'],g,row['page'],row['locus_id'],i)
  if key in keys or r['E263_prediction_index'] in indices:failure='unique original reference required'
  else:keys.add(key);indices.add(r['E263_prediction_index']);blocks[key[:-1]].append((i,j,r))
allpairs=[]
if failure is None:
 for (view,g,page,locus),rr in blocks.items():
  ordered=sorted(rr,key=lambda x:x[0])
  for (i,j,r),(ii,k,t) in zip(ordered,ordered[1:]):
   if ii!=i+1:continue
   allpairs.append(dict(view=view,group=g,page=page,locus_id=locus,previous_token_index=i,target_token_index=ii,previous_selected_index=j,target_selected_index=k,previous_reference=r,target_reference=t,previous=r['original_reference']['input_row']['token'],target=t['original_reference']['input_row']['token']))
 allpairs.sort(key=lambda r:r['previous_selected_index'])
assert readgz(R/'all_original_pairs.jsonl.gz')==allpairs
pool={(view,g):[r for r in allpairs if r['view']==view and r['group']==g] for view in VIEWS for g in GROUPS};support={view:dict(group_pairs={g:len(pool[view,g]) for g in GROUPS},supported_groups=sum(len(pool[view,g])>=MIN_PAIRS for g in GROUPS)) for view in VIEWS};ready=failure is None and all(r['supported_groups']>=MIN_SUPPORTED_GROUPS for r in support.values())
assert load(R/'support.json')==dict(input_identity_valid=failure is None,input_identity_failure=failure,witnesses=support,pre_fit_support_pass=ready)
assert frozen['pre_fit_support_pass']==ready;ex=load(R/'exposure_receipt.json');assert ex['source_sha256']==sha('results/E330/v1/selected_references.jsonl.gz') and ex['original_pairs']==len(allpairs) and ex['selected_references']==1959 and ex['native_TRAIN_only'] and ex['before_model_fitting'] and ex['no_protected_or_excluded_token_read']
grades={};models=rows=0;post_support=False;improved=False;ambiguous=False
def close(a,b):
 if isinstance(b,float):assert abs(a-b)<=TOLERANCE
 elif isinstance(b,dict):assert set(a)==set(b);[close(a[k],x) for k,x in b.items()]
 else:assert a==b
if ready:
 for vi,view in enumerate(VIEWS):
  scores=[]
  for gi,g in enumerate(GROUPS):
   training=[r for other in GROUPS if other!=g for r in pool[view,other]];evaluation=pool[view,g];assert training and all(r['group']!=g and r['view']==view for r in training)
   m=fit_reference(tuple((r['previous'],r['target']) for r in training));assert load(R/f'fit_{vi}_{gi}.json')==encode(snapshot(m));assert readgz(R/f'fit_references_{vi}_{gi}.jsonl.gz')==training
   predictions=readgz(R/f'predictions_{vi}_{gi}.jsonl.gz');assert len(predictions)==len(evaluation);sums=Counter();supported=known=novel=0
   for r,pred in zip(evaluation,predictions):
    ss,prob=probabilities(m,r['previous'],r['target']);bits={k:math.log2(p.denominator)-math.log2(p.numerator) for k,p in prob.items()};assert {k:x for k,x in pred.items() if k!='bits'}==encode(dict(reference=r,support=ss,word=prob));close(pred['bits'],bits);assert all(p>0 for p in prob.values())
    if not ss['matched']:assert prob['LOCAL']==prob['POOL']==prob['ENDING']
    sums.update(bits);supported+=ss['matched'];known+=ss['matched'] and ss['previous_in_training_pool'];novel+=ss['matched'] and not ss['previous_in_training_pool'];rows+=1
   n=len(evaluation)
   if n:score=dict(evaluation_pairs=n,supported_pairs=supported,known_supported_pairs=known,novel_supported_pairs=novel,fallback_pairs=n-supported,total_bits=dict(sums),mean_bits={k:sums[k]/n for k in MODELS},LOCAL_over_ENDING_bits=(sums['ENDING']-sums['LOCAL'])/n,LOCAL_over_POOL_bits=(sums['POOL']-sums['LOCAL'])/n)
   else:score=dict(evaluation_pairs=0,supported_pairs=0,known_supported_pairs=0,novel_supported_pairs=0,fallback_pairs=0,total_bits={k:0.0 for k in MODELS},mean_bits={k:None for k in MODELS},LOCAL_over_ENDING_bits=None,LOCAL_over_POOL_bits=None,loss_status='unavailable_empty_group')
   score=dict(view=view,group=g,group_index=gi,fit_pairs=len(training),**score);close(load(R/f'score_{vi}_{gi}.json'),score);scores.append(score);models+=1;dump(R/'audit_progress.json',dict(models=models,evaluation_rows=rows,seconds=time.perf_counter()-T));print(dict(models_checked=models,rows=rows),flush=True)
   if time.perf_counter()-T>AUDIT_SECONDS:dump(R/'audit_incomplete.json',dict(models=models,reason='registered1800secondcap',gates_not_scored=True));sys.exit(2)
  nonempty=[r for r in scores if r['evaluation_pairs']];n=sum(r['evaluation_pairs'] for r in scores);totals={k:math.fsum(r['total_bits'][k] for r in scores) for k in MODELS};means={k:totals[k]/n for k in MODELS};equal={k:math.fsum(r['mean_bits'][k] for r in nonempty)/len(nonempty) for k in MODELS}
  gains=dict(token_LOCAL_over_ENDING_bits=means['ENDING']-means['LOCAL'],token_LOCAL_over_POOL_bits=means['POOL']-means['LOCAL'],equal_group_LOCAL_over_ENDING_bits=equal['ENDING']-equal['LOCAL'],equal_group_LOCAL_over_POOL_bits=equal['POOL']-equal['LOCAL'])
  grades[view]=dict(groups=scores,evaluation_pairs=n,nonempty_groups=len(nonempty),supported_pairs=sum(r['supported_pairs'] for r in scores),known_supported_pairs=sum(r['known_supported_pairs'] for r in scores),novel_supported_pairs=sum(r['novel_supported_pairs'] for r in scores),fallback_pairs=sum(r['fallback_pairs'] for r in scores),supported_groups_ge20=sum(r['supported_pairs']>=MIN_PAIRS for r in scores),token_weighted_mean_bits=means,equal_group_mean_bits=equal,**gains)
 post_support=all(r['supported_groups_ge20']>=MIN_SUPPORTED_GROUPS for r in grades.values());gg=[r[k] for r in grades.values() for k in ('token_LOCAL_over_ENDING_bits','token_LOCAL_over_POOL_bits','equal_group_LOCAL_over_ENDING_bits','equal_group_LOCAL_over_POOL_bits')];ambiguous=any(abs(x-MARGIN)<=TOLERANCE for x in gg);improved=all(x>MARGIN+TOLERANCE for x in gg) and not ambiguous
else:
 assert load(R/'readiness_failure.json')['no_model_fitting_or_scores'] and not list(R.glob('fit_*.json')) and not list(R.glob('predictions_*.jsonl.gz'))
numerical=time.perf_counter()-T;s=load(R/'producer_summary.json');assert (s['models'],s['evaluation_pairs'],s['pre_fit_support_pass'])==(models,rows,ready)
pred=dict(original_identity_and_prefit20pairs_in3groups_both_witnesses=ready,all_original_references_fit_counts_exact_probabilities_10_fixtures=True,postfit20matched_pairs_in3groups_both_witnesses=post_support,LOCAL_gain_over_ENDING_and_POOL_gt005_both_weightings_witnesses=improved,operational_producer900_independent1800_peak1GiB=s['operational'] and numerical<=AUDIT_SECONDS)
dump(R/'grade_summary.json',grades);prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_native_contrast_pass=all(pred.values()),pre_fit_support_pass=ready,post_fit_support_pass=post_support,threshold_ambiguous=ambiguous,original_pairs=len(allpairs),models=models,evaluation_pairs=rows,word_probabilities=5*rows,scientific_fixtures=FIXTURES,all_original_groups_retained=True,independent_sorted_locus_boundaries_and_backwards_probabilities_no_producer_pair_or_probability_import=True,no_fresh_generalization_or_copying_inference=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(status='pass',scientific_gates=pred))
