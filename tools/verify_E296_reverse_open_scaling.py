from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from itertools import product
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E296_control_spec import CASES,specification,CASE_SECONDS,WORKER_SECONDS,ACTION_CAP,GROWTH_CAP
from tools.E295_forward_reference import matched_paths
O=Path('results/E296/v1');reg=load('data/metadata/E296_preregistration.json');audit=load('data/metadata/E296_audit_registration.json');assert not (O/'validation.json').exists()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h
assert load(O/'execution_binding.json')['registration_sha256']==sha('data/metadata/E296_preregistration.json')
records=readgz(O/'case_records.jsonl.gz');assert records==readgz(O/'case_progress.jsonl.gz') and len(records)==len(CASES)==36
tiny_checks=0;terms=0;pathcount=0
for index,(r,(size,bound,inventory,raw,moments)) in enumerate(zip(records,CASES)):
 assert (r['index'],r['alphabet_size'],r['bound'],r['inventory'],r['observation'],r['moments'])==(index,size,bound,inventory,raw,moments)
 spec=specification(size,bound,inventory)
 from tools.E269_control_spec import encode
 assert r['specification']==encode(spec) and r['seconds']>=0 and r['transition_calls']>=0
 assert r['status'] in ('COMPLETE','TIME_LIMIT','RESOURCE_LIMIT')
 if r['status']!='COMPLETE':
  assert 'analysis' not in r and r['incomplete_not_zero']
  if r['status']=='TIME_LIMIT':assert r['seconds']>CASE_SECONDS
  else:assert r['reason'] in ('growth-state cap; evidence incomplete','action-state cap; evidence incomplete')
  continue
 a=r['analysis'];assert 0<F(*a['evidence'])<1 and a['complete'] and a['supported'] and a['no_word_mode'] and r['seconds']<=CASE_SECONDS
 lengths={int(n):F(*p) for n,p in a['length_posterior'].items()};assert sum(lengths.values())==1 and all(1<=n<=bound*len(raw) for n in lengths)
 assert a['action_states']<=ACTION_CAP and a['growth_states']<=GROWTH_CAP
 if size==2 and bound==2:
  z=F();ls=defaultdict(F);contexts=defaultdict(F);rules=[F()]*len(spec['rules']);bg=[F()]*(2*bound);literal=F()
  for n in range(bound*len(raw)+1):
   for letters in product(spec['alphabet'],repeat=n):
    word=''.join(letters);prior=F(1,2)*F(1,2*size)**n
    e=matched_paths(word,raw,spec['units'],bound,spec['rules'],spec['background'],spec['weights']);terms+=1;pathcount+=e['paths'];joint=prior*e['mass'];z+=joint
    if joint:ls[n]+=joint
    for k,v in e['contexts'].items():contexts[k]+=prior*v
    for k,v in enumerate(e['rules']):rules[k]+=prior*v
    for k,v in enumerate(e['background']):bg[k]+=prior*v
    literal+=prior*e['literal']
  assert F(*a['evidence'])==z and lengths=={n:p/z for n,p in ls.items()}
  if moments:
   assert {ast.literal_eval(k):F(*p) for k,p in a['context_counts'].items()}=={k:p/z for k,p in contexts.items()}
   assert tuple(F(*p) for p in a['chosen_rules'])==tuple(p/z for p in rules)
   assert tuple(F(*p) for p in a['chosen_background'])==tuple(p/z for p in bg) and F(*a['chosen_literals'])==literal/z
  tiny_checks+=1
assert tiny_checks==8 and terms==152
completed=lambda rows:all(r['status']=='COMPLETE' for r in rows)
tiny=[r for r in records if r['moments']];small=[r for r in records if not r['moments'] and r['alphabet_size']<=8];large=[r for r in records if not r['moments'] and r['alphabet_size']>=24 and r['bound']==8];ev=[r for r in records if not r['moments']]
s=load(O/'summary.json');pred=dict(all36_classified_and_four_tiny_moment_cases_complete=completed(tiny),small_alphabets_all_complete=completed(small),large_alphabet_bound8_all_complete=completed(large),all32_evidence_complete_within_worker_memory_time=completed(ev) and s['memory']['peak_working_set_bytes']<2**30 and s['seconds']<=WORKER_SECONDS)
assert s['predictions']==pred and s['joint_resource_pass']==all(pred.values())
assert s['complete']==sum(r['status']=='COMPLETE' for r in records) and s['resource_limited']==sum(r['status']=='RESOURCE_LIMIT' for r in records) and s['time_limited']==sum(r['status']=='TIME_LIMIT' for r in records)
prior=prior_checks();dump(O/'validation.json',dict(status='pass',records=36,exact_tiny_comparisons=8,tiny_original_terms=terms,tiny_labelled_paths=pathcount,predictions=pred,joint_resource_pass=all(pred.values()),qualified_kernel_hash_preserved=True,larger_case_arithmetic_not_independently_enumerated=True,prior_unique_hash_checks=len(prior)))
print(dict(status='PASS',predictions=pred))
