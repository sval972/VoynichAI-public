from pathlib import Path
from fractions import Fraction as F
from math import lcm
from random import Random
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E334_fresh_control_spec import *
from tools.E295_forward_reference import source_tables,source_probability
from tools.E319_raw_mapped_forward_reference import matched_mapped_paths
from tools.E333_independent_sequence_reference import likelihoods,general_sequence,receipt,compare_receipt
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E334/v1');reg=load('data/metadata/E334_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E334_fresh_refusal_worlds_v1');check_guard('E334_fresh_structured_refusal_v1');binding=load(R/'generator_binding.json');assert load(R/'fixtures.json')==dict(tests=44,failures=0,errors=0,pass_=True)
null=tuple(tuple(F(*p) for p in r['conditional']) for r in readgz('results/E324/v1/candidate_profiles.jsonl.gz'));alt=tuple(tuple(F(*p) for p in r['conditional']) for r in readgz('results/E331/v1/alternative_profiles.jsonl.gz'));outside=readgz(R/'outside_profiles.jsonl.gz');assert len(outside)==72
terms=paths=0;expected_profiles=[]
for oi,spec in enumerate(OUTSIDE):
 alphabet,table=source_tables(spec['word_counts'],ALPHA);assert alphabet==A;priors={word:source_probability(word,table) for word in WORDS}
 for ki,key in enumerate(KEYS):
  bins=[]
  for obs in OBS:
   total=F()
   for word in WORDS:
    if len(word)>BOUND*len(obs):continue
    stats=matched_mapped_paths(word,obs,GLYPHS,BOUND,(),spec['epsilon'],(),key);total+=priors[word]*stats['mass'];terms+=1;paths+=stats['paths']
   bins.append(total)
  z=sum(bins,F());row=tuple(p/z for p in bins);matches=[i for i,p in enumerate(null) if p==row];expected=dict(index=24*oi+ki,kind=spec['kind'],key_index=ki,word_counts=spec['word_counts'],literal_map=key,epsilon=spec['epsilon'],bins=bins,normalizer=z,conditional=row,candidate_vector_matches=matches);assert outside[24*oi+ki]==encode(expected);expected_profiles.append(expected)
  dump(R/'audit_progress.json',dict(outside_profiles_checked=len(expected_profiles),original_word_terms=terms,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=5400
assert terms==398952;support=all(min(r['conditional'])>0 and not r['candidate_vector_matches'] for r in expected_profiles);assert binding['support_ready']==support and all(NEW_SOURCE!={''.join(phi[c] for c in w):n for w,n in wc.items()} for wc in SOURCES for phi in PHIS)
equality={}
for r in expected_profiles:equality.setdefault(r['conditional'],[]).append(r['index'])
assert readgz(R/'outside_equality_groups.jsonl.gz')==encode([dict(indices=ids,conditional=row) for row,ids in equality.items()])
if not support:
 assert binding['worlds']==0 and load(R/'producer_summary.json')['no_inference'];assert not (R/'blind_outputs.json').exists() and not tuple(R.glob('decisions_*.jsonl.gz'));numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',support_ready=False,predictions=dict(full_fixture_profile_stream_score_agreement=False,hybrid_infamily_atmost8=None,hybrid_strong_source_joint_atleast72_and_each24=None,all_alias_relative_confidence_exact=None,operational=True),joint_fresh_control_pass=False,original_word_terms=terms,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print('E334 support FAIL audited; no inference');sys.exit(0)
oldseeds={r['seed'] for p in ('results/E325/v1/answers.json','results/E327/v1/answers.json') for r in load(p)};worlds=[];answers=[];seeds=set()
def sample_group(rows,kind,bases):
 for hi,row in enumerate(rows):
  d=lcm(*(p.denominator for p in row));weights=[p.numerator*(d//p.denominator) for p in row];assert sum(weights)==d
  for base in bases:
   seed=100000*hi+base;assert seed not in seeds and seed not in oldseeds;seeds.add(seed);rng=Random(seed);outputs=[]
   for _ in range(N):
    v=rng.randrange(d);cumulative=0
    for i,w in enumerate(weights):
     cumulative+=w
     if v<cumulative:outputs.append(OBS[i]);break
   world=f'W{len(worlds):03d}';worlds.append(dict(world=world,outputs=outputs));answers.append(dict(world=world,kind=kind,profile_index=hi,seed=seed,true_candidate_class=hi if kind=='in_family' else None))
sample_group(null,'in_family',IN_SEEDS)
for oi,spec in enumerate(OUTSIDE):sample_group([r['conditional'] for r in expected_profiles[24*oi:24*(oi+1)]],spec['kind'],spec['seeds'])
assert load(R/'blind_outputs.json')==worlds and load(R/'answers.json')==answers and len(seeds)==len(worlds)==240
kinds=('in_family','close_channel','strong_channel','new_source');names=('GENERAL','STRUCTURED','HYBRID');grades={str(n):{kind:{name:dict(worlds=0,current_refused=0,any_checkpoint_refused=0,class_confident=0,class_confident_unrefused=0,unique_correct_infamily=0) for name in names} for kind in kinds} for n in SIZES};checks=0;misses=[]
for wi,(world,answer) in enumerate(zip(worlds,answers)):
 indices=tuple(OBS.index(y) for y in world['outputs']);saved=readgz(R/f'decisions_{wi:03d}.jsonl.gz');assert len(saved)==5;ever={name:False for name in names}
 for n,r in zip(SIZES,saved):
  assert (r['world'],r['n'])==(world['world'],n);obs=indices[:n];LL=likelihoods(null,obs);best=max(LL);total=sum(LL,F());confidence=best/total;single=confidence/24;assert single<=F(1,24);ties=[i for i,p in enumerate(LL) if p==best];assert r['ties']==ties and r['class_confident_diagnostic']==(confidence>=CONFIDENCE);compare_receipt(r['class_posterior_max'],receipt(confidence));compare_receipt(r['single_description_posterior_max'],receipt(single));general=general_sequence(obs,len(OBS));structured=sum(likelihoods(alt,obs),F())/432
  for name,q in dict(GENERAL=general,STRUCTURED=structured,HYBRID=(general+structured)/2).items():
   a=r['numerators'][name];e=q/best;refused=e>=THRESHOLD;ever[name]=ever[name] or refused;assert (a['supported'],a['refuse'],a['any_checkpoint_refused'])==(True,refused,ever[name]);compare_receipt(a['numerator'],receipt(q));compare_receipt(a['best_null'],receipt(best));compare_receipt(a['e_value'],receipt(e));g=grades[str(n)][answer['kind']][name];g['worlds']+=1;g['current_refused']+=refused;g['any_checkpoint_refused']+=ever[name];g['class_confident']+=confidence>=CONFIDENCE;g['class_confident_unrefused']+=(confidence>=CONFIDENCE) and not ever[name];g['unique_correct_infamily']+=answer['kind']=='in_family' and len(ties)==1 and ties[0]==answer['true_candidate_class']
   if n==512 and answer['kind']!='in_family' and not ever[name]:misses.append(dict(world=world['world'],kind=answer['kind'],numerator=name,class_confident=confidence>=CONFIDENCE,tied_best_profiles=ties,display_log2_e=a['e_value']['display_log2_probability']))
  checks+=1
 dump(R/'audit_progress.json',dict(worlds_checked=wi+1,checkpoints=checks,original_word_terms=terms,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=5400
assert checks==1200;s=load(R/'producer_summary.json');assert s['answers_not_read'] and s['checkpoints']==1200 and s['numerator_records']==3600;last=grades['512'];strong=[last[k]['HYBRID']['any_checkpoint_refused'] for k in ('strong_channel','new_source')];pred=dict(full_fixture_profile_stream_score_agreement=True,hybrid_infamily_atmost8=last['in_family']['HYBRID']['any_checkpoint_refused']<=8,hybrid_strong_source_joint_atleast72_and_each24=sum(strong)>=72 and min(strong)>=24,all_alias_relative_confidence_exact=True,operational=binding['operational'] and s['operational'] and time.perf_counter()-T<=5400);dump(R/'grade_summary.json',grades);dump(R/'unrefused_outside_index.json',misses);numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',support_ready=True,predictions=pred,joint_fresh_control_pass=all(pred.values()),outside_profiles=72,original_word_terms=terms,matched_writing_paths=paths,worlds=240,draws=122880,checkpoints=1200,numerator_records=3600,scientific_fixtures=44,no_old_seed_reuse=True,independent_raw_forward_sampling_Fraction_sequence_reference=True,no_grouped_or_class_diagnostic_probability_import=True,close48_excluded_only_from_declared_strong_power_gate_not_overall144_outside_rate=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(status='pass',predictions=pred,last=last))
