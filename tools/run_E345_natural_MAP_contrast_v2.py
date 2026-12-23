from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from math import log
import sys,time,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from tools.E345_natural_MAP_spec import *
from tools.E339_causal_prediction_helpers import fitted
from tools.E345_audit_helpers import dec
from tools.research_checkpoint_helpers_date_v2 import check_guard
from src.statistics.log_conditional_edit_MAP import LogConditionalEditModel
from src.statistics.rational_projected_edit_model import RationalProjectedEditModel
from src.statistics.causal_token_context_pool import CausalContextPoolPredictor
amend=load('data/metadata/E345_archive_audit_amendment_v2.json')
for p,h in amend['bindings'].items():assert sha(p)==h,p
T=time.perf_counter();reg=load('data/metadata/E345_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];assert load('results/E345/math_v1/validation.json')['qualification_pass']
for tag in ('E345_general_alphabet_math_v1','E345_independent_general_alphabet_math_v2'):check_guard(tag)
R=Path('results/E345/v1');assert not R.exists();R.mkdir(parents=True)
def lnF(p):return log(p.numerator)-log(p.denominator)
rows=0;models=0
for lang in LANGUAGES:
 for gi,g in enumerate(GROUPS[lang]):
  archived=Path('results/E339/v1');training=readgz(archived/f'fit_references_{lang}_{gi}.jsonl.gz');evaluation=[r['reference'] for r in readgz(archived/f'predictions_{lang}_{gi}.jsonl.gz')];pairs=tuple((r['previous'],r['target']) for r in training);original,old_snapshot=fitted(pairs);assert encode(old_snapshot)==load(archived/f'fit_{lang}_{gi}.json');ending=original.ending;heur=original.edit
  params={pos:{a:heur.action_probability(pos,a) for a in acts} for pos,acts in (('INTERIOR',('COPY','DELETE','SUBSTITUTE','INSERT','STOP')),('END',('INSERT','STOP')))}|{a:{c:heur.emission_probability(a,c) for c in ALPHABET} for a in ('INSERT','SUBSTITUTE')};initial=LogConditionalEditModel(params,ALPHABET);bg=[lnF(ending.word_probability(x,y)) for x,y in pairs];edits={'HEURISTIC':heur};snapshots={}
  for estimator,weight in (('STANDALONE_MAP',F(1)),('MIXTURE_MAP',FITTED_EDIT_WEIGHT)):
   new,history=initial.fit(pairs,ITERATIONS,weight,bg);projected=RationalProjectedEditModel(new.rows,ALPHABET);edits[estimator]=projected;snapshots[estimator]=dict(fitting_weight=float(weight),history=history,final_numerical_rows=new.rows,projected_rows=projected.projected_rows,projection_receipt=projected.projection_receipt)
  dump(R/f'fit_{lang}_{gi}.json',encode(dict(fit_pairs=pairs,heuristic_rows=params,numerical_initial_rows=initial.rows,MAP=snapshots,no_held_group_parameter_fit=True,old_snapshot_sha256=sha(archived/f'fit_{lang}_{gi}.json'))));savegz(R/f'fit_references_{lang}_{gi}.jsonl.gz',training)
  pools={name:CausalContextPoolPredictor(ending,model,(x for x,y in pairs),FITTED_EDIT_WEIGHT) for name,model in edits.items()};records=[];sums=Counter();supported=known=novel=0
  for reference in evaluation:
   x,y=reference['previous'],reference['target'];probs=dict(RAW=ending.base.canonical_probability(y,'OTHER'),ENDING=ending.word_probability(x,y));support=None
   for estimator,model in edits.items():
    out=pools[estimator].probabilities(x,y)
    if support is None:support=out['support']
    else:assert support==out['support']
    probs[estimator+'_EDIT']=model.word_probability(x,y);probs[estimator+'_LOCAL']=out['LOCAL'];probs[estimator+'_POOL']=out['POOL']
   assert set(probs)==set(DENSITIES) and all(v>0 for v in probs.values());bits={name:-lnF(p)/log(2) for name,p in probs.items()};sums.update(bits);supported+=support['matched'];known+=support['matched'] and support['previous_in_training_pool'];novel+=support['matched'] and not support['previous_in_training_pool'];records.append(dict(reference=reference,support=support,word=probs,bits=bits));rows+=1
  savegz(R/f'predictions_{lang}_{gi}.jsonl.gz',encode(records));n=len(records);dump(R/f'score_{lang}_{gi}.json',dict(language=lang,group=g,group_index=gi,fit_pairs=len(pairs),evaluation_pairs=n,supported_pairs=supported,known_supported_pairs=known,novel_supported_pairs=novel,fallback_pairs=n-supported,total_bits=dict(sums),mean_bits={name:sums[name]/n for name in DENSITIES},gains={e:dict(LOCAL_over_ENDING_bits=(sums['ENDING']-sums[e+'_LOCAL'])/n,LOCAL_over_POOL_bits=(sums[e+'_POOL']-sums[e+'_LOCAL'])/n) for e in ESTIMATORS},MIXTURE_MAP_LOCAL_over_HEURISTIC_LOCAL_bits=(sums['HEURISTIC_LOCAL']-sums['MIXTURE_MAP_LOCAL'])/n));models+=1
  mem=memory();dump(R/'progress.json',dict(models_completed=models,evaluation_rows=rows,seconds=time.perf_counter()-T,memory=mem));print(dict(models_completed=models,evaluation_rows=rows),flush=True)
  if time.perf_counter()-T>PRODUCER_SECONDS or mem['peak_working_set_bytes']>2*2**30 or sum(p.stat().st_size for p in R.glob('*'))>2**30:dump(R/'incomplete.json',dict(stage='natural_fitting_prediction',models_completed=models,operational_limit=True,gates_not_scored=True));sys.exit(2)
assert (models,rows)==(8,1024);dump(R/'predictions_frozen.json',dict(all8_fold_predictions_frozen_before_new_aggregate_grading=True,hashes={p.as_posix():sha(p) for pattern in ('predictions_*.jsonl.gz','score_*.json','fit_*.json','fit_references_*.jsonl.gz') for p in sorted(R.glob(pattern))},no_held_group_parameter_fit=True));dump(R/'producer_summary.json',dict(status='complete_ungraded',models=8,evaluation_pairs=1024,exact_densities=11264,MAP_fits=16,MAP_updates=256,seconds=time.perf_counter()-T,memory=memory(),exposed_source_FIT_folds_not_fresh=True,no_native_or_copying_identification=True,registration_sha256=sha('data/metadata/E345_preregistration.json')));print('8 fixed natural folds frozen; no new aggregate grading')
