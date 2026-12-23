from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from math import log
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from tools.E346_native_MAP_spec import *
from tools.E339_causal_prediction_helpers import fitted
from src.corpus.native_causal_pairs import adjacent_native_pairs
from src.statistics.log_conditional_edit_MAP import LogConditionalEditModel
from src.statistics.rational_projected_edit_model import RationalProjectedEditModel
from src.statistics.causal_token_context_pool import CausalContextPoolPredictor
T=time.perf_counter();reg=load('data/metadata/E346_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'] and load('results/E345/v1/validation.json')['scientific_joint_pass'];R=Path('results/E346/v1');assert not R.exists();R.mkdir(parents=True)
t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E340_native_causal_pairs'));assert t.wasSuccessful() and t.testsRun==10;dump(R/'fixtures.json',dict(tests=10,failures=0,errors=0,pass_=True))
split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];elig={r['group']:r for r in load('results/E329/v1/group_eligibility.json')};union=set(load('results/E329/v1/exclusion_union.json')['groups']);review=load('results/LR027/documentary_exposure_review_v2.json');selected=readgz('results/E330/v1/selected_references.jsonl.gz');assert len(selected)==1959
for r in selected:
 row=r['original_reference']['input_row'];g=r['group'];assert g in GROUPS and r['view'] in VIEWS and split[g]['split']=='train' and r['original_development_fold']==folds[g] and elig[g]['eligible_train'] and g not in union and g not in review['manual_group_inventory'];assert r['role']==('FIRST' if row['token_index']==0 else 'OTHER')
allpairs=adjacent_native_pairs(selected,VIEWS,GROUPS);old=Path('results/E340/v1');assert allpairs==readgz(old/'all_original_pairs.jsonl.gz') and len(allpairs)==1602;pool={(view,g):[r for r in allpairs if r['view']==view and r['group']==g] for view in VIEWS for g in GROUPS};support={view:dict(group_pairs={g:len(pool[view,g]) for g in GROUPS},supported_groups=sum(len(pool[view,g])>=MIN_PAIRS for g in GROUPS)) for view in VIEWS};ready=all(r['supported_groups']>=MIN_SUPPORTED_GROUPS for r in support.values());dump(R/'support.json',dict(witnesses=support,pre_fit_support_pass=ready,original_pair_identity_exact=True));dump(R/'exposure_receipt.json',dict(sole_text_archives_original_E340_and_E330=True,original_pairs=len(allpairs),selected_references=1959,native_TRAIN_only=True,before_fitting=True,no_new_native_feature_or_anchor=True,reused_development_not_fresh=True,later_unlocated_or_unretained_documentary_examples_not_certified_absent=True,relevance_review_sha256=sha('data/metadata/E346_documentary_relevance_review.json'),registration_sha256=sha('data/metadata/E346_preregistration.json')))
if not ready:dump(R/'readiness_failure.json',dict(no_model_fitting_or_scores=True,no_support_rescue=True));sys.exit(2)
def lnF(p):return log(p.numerator)-log(p.denominator)
models=rows=0
for vi,view in enumerate(VIEWS):
 for gi,g in enumerate(GROUPS):
  training=readgz(old/f'fit_references_{vi}_{gi}.jsonl.gz');expected=[r for other in GROUPS if other!=g for r in pool[view,other]];assert training==expected;evaluation=[r['reference'] for r in readgz(old/f'predictions_{vi}_{gi}.jsonl.gz')];assert evaluation==pool[view,g] and evaluation;pairs=tuple((r['previous'],r['target']) for r in training);original,old_snapshot=fitted(pairs);assert encode(old_snapshot)==load(old/f'fit_{vi}_{gi}.json');ending=original.ending;heur=original.edit
  params={pos:{a:heur.action_probability(pos,a) for a in acts} for pos,acts in (('INTERIOR',('COPY','DELETE','SUBSTITUTE','INSERT','STOP')),('END',('INSERT','STOP')))}|{a:{c:heur.emission_probability(a,c) for c in ALPHABET} for a in ('INSERT','SUBSTITUTE')};initial=LogConditionalEditModel(params,ALPHABET);bg=[lnF(ending.word_probability(x,y)) for x,y in pairs];edits={'HEURISTIC':heur};snapshots={}
  for estimator,w in (('STANDALONE_MAP',F(1)),('MIXTURE_MAP',FITTED_EDIT_WEIGHT)):
   new,h=initial.fit(pairs,ITERATIONS,w,bg);projected=RationalProjectedEditModel(new.rows,ALPHABET);edits[estimator]=projected;snapshots[estimator]=dict(fitting_weight=float(w),history=h,final_numerical_rows=new.rows,projected_rows=projected.projected_rows,projection_receipt=projected.projection_receipt)
  dump(R/f'fit_{vi}_{gi}.json',encode(dict(fit_pairs=pairs,heuristic_rows=params,numerical_initial_rows=initial.rows,MAP=snapshots,no_held_group_parameter_fit=True,old_snapshot_sha256=sha(old/f'fit_{vi}_{gi}.json'))));savegz(R/f'fit_references_{vi}_{gi}.jsonl.gz',training);pools={name:CausalContextPoolPredictor(ending,model,(x for x,y in pairs),FITTED_EDIT_WEIGHT) for name,model in edits.items()};records=[];sums=Counter();supported=known=novel=0
  for reference in evaluation:
   x,y=reference['previous'],reference['target'];probs=dict(RAW=ending.base.canonical_probability(y,'OTHER'),ENDING=ending.word_probability(x,y));ss=None
   for e,model in edits.items():
    out=pools[e].probabilities(x,y)
    if ss is None:ss=out['support']
    else:assert ss==out['support']
    probs[e+'_EDIT']=model.word_probability(x,y);probs[e+'_LOCAL']=out['LOCAL'];probs[e+'_POOL']=out['POOL']
   assert set(probs)==set(DENSITIES) and all(q>0 for q in probs.values());bits={k:-lnF(q)/log(2) for k,q in probs.items()};sums.update(bits);supported+=ss['matched'];known+=ss['matched'] and ss['previous_in_training_pool'];novel+=ss['matched'] and not ss['previous_in_training_pool'];records.append(dict(reference=reference,support=ss,word=probs,bits=bits));rows+=1
  n=len(records);savegz(R/f'predictions_{vi}_{gi}.jsonl.gz',encode(records));dump(R/f'score_{vi}_{gi}.json',dict(view=view,group=g,group_index=gi,fit_pairs=len(pairs),evaluation_pairs=n,supported_pairs=supported,known_supported_pairs=known,novel_supported_pairs=novel,fallback_pairs=n-supported,total_bits=dict(sums),mean_bits={d:sums[d]/n for d in DENSITIES},gains={e:dict(LOCAL_over_ENDING_bits=(sums['ENDING']-sums[e+'_LOCAL'])/n,LOCAL_over_POOL_bits=(sums[e+'_POOL']-sums[e+'_LOCAL'])/n) for e in ESTIMATORS},MIXTURE_MAP_LOCAL_over_HEURISTIC_LOCAL_bits=(sums['HEURISTIC_LOCAL']-sums['MIXTURE_MAP_LOCAL'])/n));models+=1;mem=memory();dump(R/'progress.json',dict(models_completed=models,evaluation_rows=rows,seconds=time.perf_counter()-T,memory=mem));print(dict(models_completed=models,evaluation_rows=rows),flush=True)
  if time.perf_counter()-T>PRODUCER_SECONDS or mem['peak_working_set_bytes']>2*2**30 or sum(p.stat().st_size for p in R.glob('*'))>2**30:dump(R/'incomplete.json',dict(stage='native_fitting_prediction',models_completed=models,operational_limit=True,gates_not_scored=True));sys.exit(2)
assert (models,rows)==(8,1602);dump(R/'predictions_frozen.json',dict(all8_fold_predictions_frozen_before_new_aggregate_grading=True,hashes={p.as_posix():sha(p) for pattern in ('predictions_*.jsonl.gz','score_*.json','fit_*.json','fit_references_*.jsonl.gz') for p in sorted(R.glob(pattern))},no_held_group_parameter_fit=True));dump(R/'producer_summary.json',dict(status='complete_ungraded',models=8,evaluation_pairs=1602,exact_densities=17622,MAP_fits=16,MAP_updates=256,seconds=time.perf_counter()-T,memory=memory(),native_TRAIN_development_exposed_not_fresh=True,no_copying_or_reading_inference=True,registration_sha256=sha('data/metadata/E346_preregistration.json')));print('8 original native folds frozen before new aggregate grading')
