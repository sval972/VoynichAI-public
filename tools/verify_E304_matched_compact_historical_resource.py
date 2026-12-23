"""Reference qualification, source lineage and completed partial-mass audit."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product
import sys,ast,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks,savegz
from tools.E269_control_spec import encode
from tools.E301_control_spec import study_input,REFERENCE_CHANNELS,REFERENCE_WORDS,REFERENCE_OUTPUTS,REFERENCE_CHECKS,CASE_SECONDS,WORKER_SECONDS,MEMORY_BYTES,ACTION_CAP,GROWTH_CAP
from tools.E295_forward_reference import matched_paths
from tools.E301_fixed_word_reference import conditional_probability
from statistics import median
T=time.perf_counter();O=Path('results/E304/v1');reg=load('data/metadata/E304_preregistration.json');audit=load('data/metadata/E304_audit_registration.json');assert not (O/'validation.json').exists()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h
assert load(O/'execution_binding.json')['registration_sha256']==sha('data/metadata/E304_preregistration.json')
prepared=study_input();data=load('data/metadata/E301_study_input.json');assert encode(prepared)==data
binding=load(O/'study_binding.json');assert binding['study_input_sha256']==sha('data/metadata/E301_study_input.json') and binding['source_snapshot_exactly_matches_E269'] and binding['no_targets_or_native']
fixture=readgz(O/'reference_qualification_records.jsonl.gz');assert len(fixture)==REFERENCE_CHECKS
keys=[(ci,word,raw) for ci in range(4) for word in REFERENCE_WORDS for raw in REFERENCE_OUTPUTS]
for r,(ci,word,raw) in zip(fixture,keys):
 assert (r['channel'],r['word'],r['observed'])==(ci,word,raw);c=REFERENCE_CHANNELS[ci]
 expected=matched_paths(word,raw,c['units'],2,c['rules'],c['background'],c['weights'])['mass']
 assert expected==F(*r['probability'])==conditional_probability(word,raw,c['units'],2,c['rules'],c['weights'],c['background'])
assert load(O/'reference_qualification.json')==dict(status='pass',exact_checks=10540)
wc=data['word_counts'];alphabet=tuple(sorted(set(''.join(wc))));snapshot=data['source_snapshot'];assert list(alphabet)==snapshot['alphabet'] and snapshot['order']==2 and F(*snapshot['alpha'])==F(1,10)
counts=defaultdict(Counter);total=0
for word,n in wc.items():
 padded=(None,None,*word,None)
 for i in range(2,len(padded)):counts[padded[i-2:i]][padded[i]]+=n;total+=n
saved={tuple(r['context']):{p['token']:p['count'] for p in r['counts']} for r in snapshot['contexts']}
assert {ctx:dict(row) for ctx,row in counts.items()}==saved and total==snapshot['total_training_events']
alpha=F(1,10);assert F(*snapshot['EOS_lower_bound'])==alpha/(total+alpha*(len(alphabet)+1))
def source_probability(word):
 if any(c not in alphabet for c in word):return F()
 mass=F(1);padded=(None,None,*word,None)
 for i in range(2,len(padded)):
  row=counts.get(padded[i-2:i],{});mass*=F(row.get(padded[i],0)+alpha,sum(row.values())+alpha*(len(alphabet)+1))
 return mass
records=readgz(O/'case_records.jsonl.gz');assert records==readgz(O/'case_progress.jsonl.gz') and len(records)==12
partial=[];moment_checks=0;empty_checks=0;source_word_checks=0
for r,case in zip(records,data['cases']):
 query=data['queries'][case['query']];rules=tuple(tuple(v) for v in data['rules']) if case['channel']=='FROZEN_TOP1_UNIFORM' else ();units=tuple(data['units'])
 assert all(r[k]==v for k,v in case.items()) and r['kind']==query['kind'] and r['observation']==query['raw'] and r['rule_count']==len(rules)
 assert r['status'] in ('COMPLETE','RESOURCE_LIMIT','TIME_LIMIT','MEMORY_LIMIT')
 if r['status']!='COMPLETE':
  assert 'analysis' not in r and r['incomplete_not_zero']
  if r['status']=='TIME_LIMIT':assert r['limit_snapshot']['criterion']=='TIME' and r['limit_snapshot']['seconds']>CASE_SECONDS
  elif r['status']=='MEMORY_LIMIT':assert r['limit_snapshot']['criterion']=='MEMORY' and r['limit_snapshot']['memory']['working_set_bytes']>MEMORY_BYTES
  else:assert r['reason'] in ('growth-state cap; evidence incomplete','action-state cap; evidence incomplete')
  partial.append(dict(case=r['index'],status='INCOMPLETE_NO_PROBABILITY_OR_PARTIAL_DIAGNOSTIC'));continue
 a=r['analysis'];z=F(*a['evidence']);assert a['complete'] and a['no_word_mode'] and a['supported']==bool(z) and 0<=z<=1 and r['seconds']<=CASE_SECONDS
 assert a['action_states']<=ACTION_CAP and a['growth_states']<=GROWTH_CAP and r['memory']['working_set_bytes']<=MEMORY_BYTES
 lengths={int(n):F(*p) for n,p in a['length_posterior'].items()};assert (sum(lengths.values())==1 if z else lengths=={})
 assert all(0<=n<=8*len(query['raw']) for n in lengths)
 if query['kind']=='EMPTY':assert z==source_probability('') and lengths=={0:F(1)};empty_checks+=1
 terms=[]
 for word in query['reference_words']:
  pi=source_probability(word);q=conditional_probability(word,query['raw'],units,8,rules,(F(1),)*len(rules),F(1,1000));terms.append(dict(word=word,source_probability=pi,channel_probability=q,joint=pi*q));source_word_checks+=1
 bound=sum(t['joint'] for t in terms);assert 0<=bound<=z
 partial.append(dict(case=r['index'],status='PARTIAL_MASS_BOUND_CHECKED_NOT_WORD_MODE',terms=terms,partial_mass=bound,open_evidence=z,partial_posterior_mass=bound/z if z else None))
 if r['moments']:
  cr=tuple(F(*p) for p in a['chosen_rules']);cb=tuple(F(*p) for p in a['chosen_background']);cl=F(*a['chosen_literals']);ctx={ast.literal_eval(k):F(*p) for k,p in a['context_counts'].items()}
  assert sum(cr)+sum(cb)+cl==sum(ctx.values())
  assert cl+sum(len(s)*p for (s,u),p in zip(rules,cr))+sum((i%8+1)*p for i,p in enumerate(cb))==sum(n*p for n,p in lengths.items());moment_checks+=1
 if time.perf_counter()-T>900:raise RuntimeError('registered independent mathematical audit cap')
savegz(O/'independent_partial_mass_checks.jsonl.gz',encode(partial));s=load(O/'summary.json');complete=lambda rs:all(r['status']=='COMPLETE' for r in rs)
empty=[r for r in records if r['kind']=='EMPTY'];ev=[r for r in records if not r['moments']];mom=[r for r in records if r['moments']]
pred=dict(all12_classified_four_empty_complete_reference10540_pass=complete(empty),all8_evidence_complete_positive_within_limits=complete(ev) and all(r['analysis']['supported'] for r in ev),all4_full_moments_complete_conserve=complete(mom),completed_empty_source_partial_checks_and_resources=s['seconds']<=WORKER_SECONDS and s['memory']['peak_working_set_bytes']<2**30)
old=readgz('results/E301/v1/case_records.jsonl.gz');common=[(n,o) for n,o in zip(records,old) if n['status']==o['status']=='COMPLETE'];assert all(n['analysis']==o['analysis'] for n,o in common)
rescued=sum(n['status']=='COMPLETE' and o['status']!='COMPLETE' for n,o in zip(records,old));lost=sum(n['status']!='COMPLETE' and o['status']=='COMPLETE' for n,o in zip(records,old))
old_empty=median(o['constructor_seconds'] for o in old if o['kind']=='EMPTY');new_empty=median(n['constructor_seconds'] for n in records if n['kind']=='EMPTY')
pred['all_four_old_complete_equal_zero_lost_and_empty_constructor_half']=len(common)==4 and lost==0 and new_empty<=old_empty/2
assert s['common_complete_cases']==len(common) and s['rescued_cases']==rescued and s['lost_complete_cases']==lost and s['old_median_empty_constructor_seconds']==old_empty and s['new_median_empty_constructor_seconds']==new_empty
assert readgz(O/'old_new_constructor_records.jsonl.gz')==[dict(case=n['index'],old_status=o['status'],new_status=n['status'],old_constructor_seconds=o['constructor_seconds'],new_constructor_seconds=n['constructor_seconds']) for n,o in zip(records,old)]
assert s['predictions']==pred and s['joint_resource_pass']==all(pred.values()) and s['complete']==sum(r['status']=='COMPLETE' for r in records)
for name,status in [('resource_limited','RESOURCE_LIMIT'),('time_limited','TIME_LIMIT'),('memory_limited','MEMORY_LIMIT')]:assert s[name]==sum(r['status']==status for r in records)
assert s['source_alphabet']==len(alphabet) and s['marker_units']==len(units) and s['frozen_rules']==len(data['rules']) and s['training_vocabulary']==len(wc) and s['reference_checks']==10540
prior=prior_checks();dump(O/'validation.json',dict(status='pass',cases=12,common_complete_cases=len(common),rescued_cases=rescued,lost_complete_cases=lost,reference_conditional_probability_checks=10540,source_snapshot_reconstruction_exact=True,source_word_probability_checks=source_word_checks,partial_mass_checks=sum(r['status']=='PARTIAL_MASS_BOUND_CHECKED_NOT_WORD_MODE' for r in partial),empty_evidence_checks=empty_checks,completed_moment_conservation_checks=moment_checks,predictions=pred,joint_resource_pass=all(pred.values()),open_historical_sum_not_exhaustively_enumerated=True,no_reverse_producer_source_potential_imports=True,no_targets_native_fitting_or_word_mode=True,known_language_supervision=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-T))
print(dict(status='PASS',predictions=pred))
