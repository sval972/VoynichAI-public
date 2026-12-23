from pathlib import Path
from collections import Counter
import sys,time,math
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E339_natural_causal_spec import *
from tools.E339_independent_causal_reference import fit_reference,snapshot,probabilities
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E339/v1');reg=load('data/metadata/E339_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E339_natural_causal_contrast_v1');assert load(R/'fixtures.json')==dict(tests=10,failures=0,errors=0,pass_=True)
frozen=load(R/'predictions_frozen.json');assert frozen['all_predictions_frozen_before_aggregate_comparison'] and frozen['no_held_group_parameter_fit']
for p,h in frozen['hashes'].items():assert sha(p)==h,p
pool={};inventory=[]
for lang in LANGUAGES:
 selected={g:[] for g in GROUPS[lang]};visited=[]
 for paragraph in readgz(Path(f'results/E087/v1/{lang}/paragraph_spans.jsonl.gz')):
  assert paragraph['usage']=='fit'
  if paragraph['group'] not in selected:continue
  rows=[];spans=paragraph['spans']
  for i,previous in enumerate(spans):
   if i+2>=len(spans):continue
   delimiter=spans[i+1];target=spans[i+2]
   if previous['kind']!='word' or delimiter['kind']!='delimiter' or target['kind']!='word':continue
   if not previous['eligible'] or not target['eligible'] or previous['hyphen_adjacent'] or target['hyphen_adjacent']:continue
   if not delimiter['surface'] or any(not c.isspace() for c in delimiter['surface']):continue
   assert (previous['span_index']+1,delimiter['span_index']+1)==(delimiter['span_index'],target['span_index']) and previous['end']==delimiter['start'] and delimiter['end']==target['start']
   assert previous['target'] and target['target'] and not (set(previous['target']+target['target'])-set(ALPHABET))
   rows.append(dict(language=lang,view=paragraph['view'],group=paragraph['group'],paragraph_id=paragraph['paragraph_id'],paragraph_text_sha256=paragraph['paragraph_text_sha256'],previous_token_id=previous['token_id'],target_token_id=target['token_id'],previous_span_index=previous['span_index'],target_span_index=target['span_index'],previous_start=previous['start'],previous_end=previous['end'],target_start=target['start'],target_end=target['end'],delimiter_surface=delimiter['surface'],previous_surface=previous['surface'],target_surface=target['surface'],previous=previous['target'],target=target['target'],source_usage='fit',normalization='unchanged E087 ASCII26; no E212 canonical23 conversion'))
  selected[paragraph['group']].extend(rows);visited.append(dict(language=lang,group=paragraph['group'],paragraph_id=paragraph['paragraph_id'],paragraph_text_sha256=paragraph['paragraph_text_sha256'],eligible_whitespace_pairs=len(rows)))
 assert readgz(R/f'visited_{lang}.jsonl.gz')==visited
 for gi,g in enumerate(GROUPS[lang]):
  rr=selected[g];pool[lang,g]=rr;assert readgz(R/f'pairs_{lang}_{gi}.jsonl.gz')==rr;inventory.append(dict(language=lang,group=g,group_index=gi,all_eligible_pairs=len(rr),fit_available_pairs=min(len(rr),FIT_QUOTA),evaluation_pairs=min(len(rr),EVALUATION_QUOTA),ready=len(rr)>=MIN_GROUP_PAIRS))
ready=all(r['ready'] for r in inventory);assert load(R/'source_inventory.json')==dict(groups=inventory,readiness_pass=ready,no_group_replacement=True,source_pair_only_not_native=True)
grades={};models=rows=0;support_ready=False
if ready:
 for lang in LANGUAGES:
  scores=[]
  for gi,g in enumerate(GROUPS[lang]):
   training=[r for other in GROUPS[lang] if other!=g for r in pool[lang,other][:FIT_QUOTA]];evaluation=pool[lang,g][:EVALUATION_QUOTA];pairs=tuple((r['previous'],r['target']) for r in training);m=fit_reference(pairs);assert load(R/f'fit_{lang}_{gi}.json')==encode(snapshot(m));assert readgz(R/f'fit_references_{lang}_{gi}.jsonl.gz')==training
   predictions=readgz(R/f'predictions_{lang}_{gi}.jsonl.gz');assert len(predictions)==len(evaluation);sums=Counter();supported=known=novel=0
   for r,pred in zip(evaluation,predictions):
    support,prob=probabilities(m,r['previous'],r['target']);bits={k:math.log2(p.denominator)-math.log2(p.numerator) for k,p in prob.items()}
    assert {k:v for k,v in pred.items() if k!='bits'}==encode(dict(reference=r,support=support,word=prob));assert all(abs(pred['bits'][k]-x)<=AMBIGUITY_TOLERANCE for k,x in bits.items());assert all(p>0 for p in prob.values())
    if not support['matched']:assert prob['LOCAL']==prob['POOL']==prob['ENDING']
    sums.update(bits);supported+=support['matched'];known+=support['matched'] and support['previous_in_training_pool'];novel+=support['matched'] and not support['previous_in_training_pool'];rows+=1
   n=len(evaluation);score=dict(language=lang,group=g,group_index=gi,fit_pairs=len(training),evaluation_pairs=n,supported_pairs=supported,known_supported_pairs=known,novel_supported_pairs=novel,fallback_pairs=n-supported,total_bits=dict(sums),mean_bits={k:sums[k]/n for k in ('RAW','ENDING','EDIT','LOCAL','POOL')},LOCAL_over_ENDING_bits=(sums['ENDING']-sums['LOCAL'])/n,LOCAL_over_POOL_bits=(sums['POOL']-sums['LOCAL'])/n)
   producer=load(R/f'score_{lang}_{gi}.json')
   for k,x in score.items():
    if isinstance(x,float):assert abs(producer[k]-x)<=AMBIGUITY_TOLERANCE
    elif isinstance(x,dict):assert all(abs(producer[k][a]-b)<=AMBIGUITY_TOLERANCE for a,b in x.items())
    else:assert producer[k]==x
   scores.append(score);models+=1;dump(R/'audit_progress.json',dict(models=models,evaluation_rows=rows,seconds=time.perf_counter()-T));print(dict(models_checked=models,rows=rows),flush=True)
   if time.perf_counter()-T>AUDIT_SECONDS:dump(R/'audit_incomplete.json',dict(models=models,reason='registered1800secondcap',gates_not_scored=True));sys.exit(2)
  count=sum(r['evaluation_pairs'] for r in scores);totals={k:sum(r['total_bits'][k] for r in scores) for k in ('RAW','ENDING','EDIT','LOCAL','POOL')}
  grades[lang]=dict(groups=scores,evaluation_pairs=count,supported_pairs=sum(r['supported_pairs'] for r in scores),known_supported_pairs=sum(r['known_supported_pairs'] for r in scores),novel_supported_pairs=sum(r['novel_supported_pairs'] for r in scores),fallback_pairs=sum(r['fallback_pairs'] for r in scores),supported_groups_ge25=sum(r['supported_pairs']>=MIN_SUPPORTED_PAIRS for r in scores),token_weighted_mean_bits={k:totals[k]/count for k in totals},equal_group_mean_bits={k:sum(r['mean_bits'][k] for r in scores)/4 for k in totals},token_weighted_LOCAL_over_ENDING_bits=(totals['ENDING']-totals['LOCAL'])/count,token_weighted_LOCAL_over_POOL_bits=(totals['POOL']-totals['LOCAL'])/count,equal_group_LOCAL_over_ENDING_bits=sum(r['LOCAL_over_ENDING_bits'] for r in scores)/4,equal_group_LOCAL_over_POOL_bits=sum(r['LOCAL_over_POOL_bits'] for r in scores)/4)
 support_ready=all(r['supported_groups_ge25']>=3 for r in grades.values())
else:
 assert load(R/'readiness_failure.json')['no_model_fitting_or_scores'];assert not list(R.glob('predictions_*.jsonl.gz')) and not list(R.glob('fit_*.json'))
numeric=time.perf_counter()-T;s=load(R/'producer_summary.json');assert (s['models'],s['evaluation_pairs'],s['source_readiness_pass'])==(models,rows,ready)
pred=dict(all8_fixed_source_groups_ge25=ready,all_original_references_fit_counts_released_probabilities_10_fixtures_exact=True,all_target_rows_common_fallback_positive_EOS_retained=ready and models==8,supported_ge25_in_ge3groups_each_language=support_ready,operational_producer1200_independent1800_peak1GiB=s['operational'] and numeric<=AUDIT_SECONDS)
dump(R/'grade_summary.json',grades);prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_contrast_readiness_pass=all(pred.values()),source_readiness_pass=ready,support_ready=support_ready,models=models,evaluation_pairs=rows,word_probabilities=rows*5,scientific_fixtures=10,source_groups_fixed_no_replacement=True,independent_original_triples_counts_backwards_edit_no_extractor_or_probability_import=True,numerical_seconds=numeric,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T))
print(dict(status='pass',scientific_gates=pred))
