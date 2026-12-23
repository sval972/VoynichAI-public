from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from hashlib import sha256
import sys,time,platform,unittest,random,math
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from tools.E338_causal_mechanism_spec import *
from src.statistics.causal_control_generator import exact_choice,generate_character_word,generate_edit_word
from src.statistics.causal_token_edit_probability import CausalTokenEditModel,EndingContextModel
from src.statistics.causal_token_context_pool import CausalContextPoolPredictor
T=time.perf_counter();reg=load('data/metadata/E338_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E338/v1');assert not R.exists();R.mkdir(parents=True)
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E338_causal_control_generator'));assert test.wasSuccessful() and test.testsRun==10
dump(R/'fixtures.json',dict(tests=10,failures=0,errors=0,pass_=True));index=[];answers=[]
for role in ROLES:
 for seed in SEEDS[role]:
  rid=sha256(f'E338|{role}|{seed}'.encode()).hexdigest()[:24];rng=random.Random(seed)
  previous,trace=generate_character_word(rng,ALPHABET,RAW_ROW,max_actions=MAX_ACTIONS,max_length=MAX_WORD_LENGTH)
  initial=dict(word=previous,trace=trace);pairs=[];events=[]
  for i in range(TRAIN_PAIRS+RESERVED_PAIRS):
   component_draw=None;component='RAW' if role=='IID' else 'ENDING'
   if role=='FULL_WORD_EDIT':component,component_draw=exact_choice(rng,{'ENDING':1-TRUE_EDIT_WEIGHT,'EDIT':TRUE_EDIT_WEIGHT})
   if component=='EDIT':target,trace=generate_edit_word(rng,ALPHABET,previous,EDIT_ROWS,EMISSION_ROWS,MAX_ACTIONS,MAX_WORD_LENGTH)
   else:target,trace=generate_character_word(rng,ALPHABET,RAW_ROW,ENDING_ROWS.get(previous[-1]) if component=='ENDING' and previous else None,MAX_ACTIONS,MAX_WORD_LENGTH)
   pairs.append(dict(pair_index=i,phase='FIT' if i<TRAIN_PAIRS else 'RESERVED',previous=previous,target=target))
   events.append(dict(pair_index=i,component=component,component_draw=component_draw,trace=trace));previous=target
  savegz(R/f'blind_{rid}.jsonl.gz',pairs);savegz(R/f'answers_{rid}.jsonl.gz',encode(events));answers.append(dict(request_id=rid,role=role,seed=seed,initial=initial));index.append(dict(request_id=rid))
dump(R/'blind_index.json',index);dump(R/'audit_only_answers.json',encode(answers));del answers,events,pairs
dump(R/'generation_binding.json',dict(worlds=len(index),pairs=6144,generated_words=6156,blind_sha256=sha(R/'blind_index.json'),answer_sha256=sha(R/'audit_only_answers.json'),seconds=time.perf_counter()-T,proper_unbounded_laws_no_target_length=True,all_generation_complete_before_predictions=True))
rows=0
for wi,item in enumerate(index):
 rid=item['request_id'];from tools.run_positional_inventory import readgz
 pairs=readgz(R/f'blind_{rid}.jsonl.gz');fit=tuple((r['previous'],r['target']) for r in pairs[:TRAIN_PAIRS]);reserved=pairs[TRAIN_PAIRS:]
 edit=CausalTokenEditModel(ALPHABET,ACTION_ALPHA,EMISSION_ALPHA).fit(fit);ending=EndingContextModel(ALPHABET,ENDING_STRENGTH).fit(fit);model=CausalContextPoolPredictor(ending,edit,(p for p,t in fit),FITTED_EDIT_WEIGHT);base=ending.base
 snapshot=dict(fit_pairs=fit,alignments=edit.alignments,action_counts={k:dict(sorted(v.items())) for k,v in sorted(edit.action_counts.items())},emission_counts={k:dict(sorted(v.items())) for k,v in sorted(edit.emission_counts.items())},ending_first_counts={k:dict(sorted(v.items())) for k,v in sorted(ending.first_counts.items())},source_counts2=[dict(role=r,context=c,counts=dict(sorted(v.items()))) for (r,c),v in sorted(base.counts.items())],source_counts1=[dict(role=r,previous=c,counts=dict(sorted(v.items()))) for (r,c),v in sorted(base.first_counts.items())],source_counts0=[dict(role=r,counts=dict(sorted(v.items()))) for r,v in sorted(base.unigram_counts.items())],source_character_EOS_events=base.total_training_characters,pool_word_frequencies=dict(sorted(model.frequencies.items())))
 dump(R/f'fit_{rid}.json',encode(snapshot));records=[];sums=Counter();supported=known_supported=novel_supported=0
 for r in reserved:
  previous,target=r['previous'],r['target'];out=model.probabilities(previous,target);prob={k:out[k] for k in ('ENDING','LOCAL','POOL')};prob['RAW']=base.canonical_probability(target,'OTHER');prob['EDIT']=edit.word_probability(previous,target);assert all(p>0 for p in prob.values())
  bits={k:math.log2(p.denominator)-math.log2(p.numerator) for k,p in prob.items()};sums.update(bits);support=out['support'];supported+=support['matched'];known_supported+=support['matched'] and support['previous_in_training_pool'];novel_supported+=support['matched'] and not support['previous_in_training_pool']
  records.append(dict(pair_index=r['pair_index'],previous=previous,target=target,support=support,word=prob,bits=bits));rows+=1
 savegz(R/f'predictions_{rid}.jsonl.gz',encode(records))
 summary=dict(request_id=rid,fit_pairs=TRAIN_PAIRS,reserved_pairs=RESERVED_PAIRS,supported_pairs=supported,known_supported_pairs=known_supported,novel_supported_pairs=novel_supported,fallback_pairs=RESERVED_PAIRS-supported,mean_bits={k:sums[k]/RESERVED_PAIRS for k in ('RAW','ENDING','EDIT','LOCAL','POOL')},LOCAL_over_ENDING_bits=(sums['ENDING']-sums['LOCAL'])/RESERVED_PAIRS,LOCAL_over_POOL_bits=(sums['POOL']-sums['LOCAL'])/RESERVED_PAIRS)
 dump(R/f'score_{rid}.json',summary);dump(R/'progress.json',dict(worlds=wi+1,reserved_rows=rows,seconds=time.perf_counter()-T));print(dict(worlds=wi+1,reserved_rows=rows),flush=True)
 if time.perf_counter()-T>PRODUCER_SECONDS:dump(R/'incomplete.json',dict(stage='fitting_prediction',worlds_completed=wi+1,reason='registered1200secondcap',gates_not_scored=True));sys.exit(2)
elapsed=time.perf_counter()-T;mem=memory();assert rows==3072
dump(R/'predictions_frozen.json',dict(all12_world_predictions_frozen_before_role_grading=True,hashes={p.as_posix():sha(p) for p in sorted(R.glob('predictions_*.jsonl.gz'))}|{p.as_posix():sha(p) for p in sorted(R.glob('score_*.json'))},no_reserved_parameter_fit=True))
dump(R/'producer_summary.json',dict(status='complete_ungraded',worlds=12,fit_pairs=3072,reserved_pairs=3072,scientific_fixtures=10,seconds=elapsed,memory=mem,operational=elapsed<=PRODUCER_SECONDS and mem['peak_working_set_bytes']<2**30,no_native_counts_or_copying_identification=True,registration_sha256=sha('data/metadata/E338_preregistration.json')))
print('E338 bounded causal controls predicted; answers remain ungraded')
