from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from hashlib import sha256
import sys,time,platform,random,math
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from tools.E344_conditional_MAP_control_spec import *
from tools.research_checkpoint_helpers_date_v2 import check_guard
from src.statistics.causal_control_generator import exact_choice,generate_character_word,generate_edit_word
from src.statistics.causal_token_edit_probability import CausalTokenEditModel,EndingContextModel
from src.statistics.causal_token_context_pool import CausalContextPoolPredictor
from src.statistics.log_conditional_edit_MAP import LogConditionalEditModel
from src.statistics.rational_projected_edit_model import RationalProjectedEditModel
T=time.perf_counter();reg=load('data/metadata/E344_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];assert load('results/E344/math_v1/validation.json')['qualification_pass']
for tag in ('E344_projection_pool_math_v1','E344_independent_projection_pool_math_v1'):check_guard(tag)
R=Path('results/E344/v1');assert not R.exists();R.mkdir(parents=True)
def lnF(p):return math.log(p.numerator)-math.log(p.denominator)
index=[];answers=[]
for role in ROLES:
 for seed in SEEDS[role]:
  rid=sha256(f'E344|{role}|{seed}'.encode()).hexdigest()[:24];rng=random.Random(seed);previous,trace=generate_character_word(rng,ALPHABET,RAW_ROW,max_actions=MAX_ACTIONS,max_length=MAX_WORD_LENGTH);initial=dict(word=previous,trace=trace);pairs=[];events=[]
  try:
   for i in range(TRAIN_PAIRS+RESERVED_PAIRS):
    draw=None;component='RAW' if role=='IID' else 'ENDING'
    if role=='FULL_WORD_EDIT':component,draw=exact_choice(rng,{'ENDING':1-TRUE_EDIT_WEIGHT,'EDIT':TRUE_EDIT_WEIGHT})
    if component=='EDIT':target,trace=generate_edit_word(rng,ALPHABET,previous,EDIT_ROWS,EMISSION_ROWS,MAX_ACTIONS,MAX_WORD_LENGTH)
    else:target,trace=generate_character_word(rng,ALPHABET,RAW_ROW,ENDING_ROWS.get(previous[-1]) if component=='ENDING' and previous else None,MAX_ACTIONS,MAX_WORD_LENGTH)
    pairs.append(dict(pair_index=i,phase='FIT' if i<TRAIN_PAIRS else 'RESERVED',previous=previous,target=target));events.append(dict(pair_index=i,component=component,component_draw=draw,trace=trace));previous=target
  except Exception as exc:
   savegz(R/f'partial_blind_{rid}.jsonl.gz',pairs);savegz(R/f'partial_answers_{rid}.jsonl.gz',encode(events));dump(R/'incomplete.json',dict(stage='generation',request_id=rid,completed_pairs=len(pairs),error_type=type(exc).__name__,error=str(exc),no_redraw_or_truncation=True));raise
  savegz(R/f'blind_{rid}.jsonl.gz',pairs);savegz(R/f'answers_{rid}.jsonl.gz',encode(events));answers.append(dict(request_id=rid,role=role,seed=seed,initial=initial));index.append(dict(request_id=rid))
dump(R/'blind_index.json',index);dump(R/'audit_only_answers.json',encode(answers));dump(R/'generation_binding.json',dict(worlds=24,pairs=18432,initial_plus_target_words=18456,all_generation_complete_before_fitting=True,blind_sha256=sha(R/'blind_index.json'),answer_sha256=sha(R/'audit_only_answers.json'),seconds=time.perf_counter()-T));del answers,pairs,events
rows=0
for wi,item in enumerate(index):
 rid=item['request_id'];pairs=readgz(R/f'blind_{rid}.jsonl.gz');fit=tuple((r['previous'],r['target']) for r in pairs[:TRAIN_PAIRS]);reserved=pairs[TRAIN_PAIRS:]
 heur=CausalTokenEditModel(ALPHABET,ACTION_ALPHA,EMISSION_ALPHA).fit(fit);ending=EndingContextModel(ALPHABET,ENDING_STRENGTH).fit(fit);raw=ending.base
 params={pos:{a:heur.action_probability(pos,a) for a in acts} for pos,acts in (('INTERIOR',('COPY','DELETE','SUBSTITUTE','INSERT','STOP')),('END',('INSERT','STOP')))}|{a:{c:heur.emission_probability(a,c) for c in ALPHABET} for a in ('INSERT','SUBSTITUTE')};initial=LogConditionalEditModel(params);bg=[lnF(ending.word_probability(x,y)) for x,y in fit]
 edits={'HEURISTIC':heur};map_snapshots={}
 for estimator,weight in (('STANDALONE_MAP',F(1)),('MIXTURE_MAP',FITTED_EDIT_WEIGHT)):
  new,history=initial.fit(fit,ITERATIONS,weight,bg);projected=RationalProjectedEditModel(new.rows,ALPHABET);edits[estimator]=projected;map_snapshots[estimator]=dict(fitting_weight=float(weight),history=history,final_numerical_rows=new.rows,projected_rows=projected.projected_rows,projection_receipt=projected.projection_receipt)
 dump(R/f'fit_{rid}.json',encode(dict(fit_pairs=fit,heuristic_rows=params,numerical_initial_rows=initial.rows,MAP=map_snapshots,no_reserved_parameter_fit=True)))
 pools={name:CausalContextPoolPredictor(ending,model,(x for x,y in fit),FITTED_EDIT_WEIGHT) for name,model in edits.items()};records=[];sums=Counter();supported=known=novel=0
 for r in reserved:
  x,y=r['previous'],r['target'];probs=dict(RAW=raw.canonical_probability(y,'OTHER'),ENDING=ending.word_probability(x,y));support=None
  for estimator,model in edits.items():
   out=pools[estimator].probabilities(x,y)
   if support is None:support=out['support']
   else:assert support==out['support']
   probs[f'{estimator}_EDIT']=model.word_probability(x,y);probs[f'{estimator}_LOCAL']=out['LOCAL'];probs[f'{estimator}_POOL']=out['POOL']
  assert set(probs)==set(DENSITIES) and all(v>0 for v in probs.values());bits={name:-lnF(p)/math.log(2) for name,p in probs.items()};sums.update(bits);supported+=support['matched'];known+=support['matched'] and support['previous_in_training_pool'];novel+=support['matched'] and not support['previous_in_training_pool'];records.append(dict(pair_index=r['pair_index'],previous=x,target=y,support=support,word=probs,bits=bits));rows+=1
 savegz(R/f'predictions_{rid}.jsonl.gz',encode(records));score=dict(request_id=rid,fit_pairs=TRAIN_PAIRS,reserved_pairs=RESERVED_PAIRS,supported_pairs=supported,known_supported_pairs=known,novel_supported_pairs=novel,fallback_pairs=RESERVED_PAIRS-supported,mean_bits={name:sums[name]/RESERVED_PAIRS for name in DENSITIES},gains={estimator:dict(LOCAL_over_ENDING_bits=(sums['ENDING']-sums[f'{estimator}_LOCAL'])/RESERVED_PAIRS,LOCAL_over_POOL_bits=(sums[f'{estimator}_POOL']-sums[f'{estimator}_LOCAL'])/RESERVED_PAIRS) for estimator in ESTIMATORS},MIXTURE_MAP_LOCAL_over_HEURISTIC_LOCAL_bits=(sums['HEURISTIC_LOCAL']-sums['MIXTURE_MAP_LOCAL'])/RESERVED_PAIRS);dump(R/f'score_{rid}.json',score)
 mem=memory();dump(R/'progress.json',dict(worlds_completed=wi+1,reserved_rows=rows,seconds=time.perf_counter()-T,memory=mem));print(dict(worlds=wi+1,reserved_rows=rows),flush=True)
 if time.perf_counter()-T>PRODUCER_SECONDS or mem['peak_working_set_bytes']>2*2**30 or sum(p.stat().st_size for p in R.glob('*'))>2**30:
  dump(R/'incomplete.json',dict(stage='fitting_prediction',worlds_completed=wi+1,operational_limit=True,gates_not_scored=True));sys.exit(2)
assert rows==6144;dump(R/'predictions_frozen.json',dict(all24_world_predictions_frozen_before_role_grading=True,hashes={p.as_posix():sha(p) for pattern in ('predictions_*.jsonl.gz','score_*.json','fit_*.json') for p in sorted(R.glob(pattern))},no_reserved_parameter_fit=True));dump(R/'producer_summary.json',dict(status='complete_ungraded',worlds=24,fit_pairs=12288,reserved_pairs=6144,exact_densities=67584,MAP_fits=48,MAP_updates=768,seconds=time.perf_counter()-T,memory=memory(),no_native_or_mechanism_identification=True,registration_sha256=sha('data/metadata/E344_preregistration.json')));print('24 fresh worlds predicted and frozen; no role grades yet')
