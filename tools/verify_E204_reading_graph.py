"""Independent direct substring edges and complete path enumeration, with long closed-form recurrence checks."""
from pathlib import Path
import sys,json,itertools,unittest,time
from functools import lru_cache
from collections import defaultdict
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E204/v1');r=load('data/metadata/E204_preregistration.json');assert not (O/'validation.json').exists();start=time.perf_counter()
for group in ('inputs','code'):
 for p,h in r[group].items():assert sha(p)==h
q=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_reading_graph'));assert q.wasSuccessful() and q.testsRun==18
def enumerate_graph(text,book):
 n=len(text);matches=[]
 for i in range(n):
  group=[]
  for j in range(i+1,n+1):
   for label in sorted(set(book.get(text[i:j],[]))):group.append(dict(start=i,end=j,plaintext=label))
  matches.append(group)
 @lru_cache(None)
 def paths(i):
  if i==n:return (('',0),)
  result=[]
  for edge in matches[i]:
   for suffix,count in paths(edge['end']):result.append((edge['plaintext']+suffix,count+1))
  return tuple(result)
 states=[]
 for i in range(n+1):
  ps=paths(i)
  if ps:states.append(dict(paths=len(ps),minimum_components=min(x[1] for x in ps),maximum_components=max(x[1] for x in ps),minimum_plaintext_length=min(len(x[0]) for x in ps),maximum_plaintext_length=max(len(x[0]) for x in ps),lexical_minimum=min(x[0] for x in ps),lexical_maximum=max(x[0] for x in ps)))
  else:states.append(dict(paths=0,minimum_components=None,maximum_components=None,minimum_plaintext_length=None,maximum_plaintext_length=None,lexical_minimum=None,lexical_maximum=None))
 # Enumerate each prefix independently to recover forward path counts.
 def prefix_count(prefix):
  @lru_cache(None)
  def rec(i):
   if i==len(prefix):return 1
   return sum(len(set(book.get(prefix[i:j],[])))*rec(j) for j in range(i+1,len(prefix)+1))
  return rec(0)
 forward=[prefix_count(text[:i]) for i in range(n+1)];edges=[{**e,'active':bool(forward[e['start']] and states[e['end']]['paths'])} for group in matches for e in group];first=states[0];result=dict(ciphertext=text,**first,supported=first['paths']>0,readable_nonempty=bool(text) and first['paths']>0,unique_plaintext=first['paths']>0 and first['lexical_minimum']==first['lexical_maximum'],node_states=states,forward_path_counts=forward,edges=edges);return result,len(paths(0))
original={'x':['a'],'xx':['b'],'y':['c'],'xy':['ab'],'yy':['cc'],'yx':['d']};swap={'a':'d','b':'c','c':'b','d':'a'};books={'original':original,'bijective_labels':{k:[''.join(swap[c] for c in p) for p in v] for k,v in original.items()}};assert books==load(O/'invented_codebooks.json');queries=[''.join(x) for n in range(9) for x in itertools.product(('x','y'),repeat=n)];saved=[json.loads(x) for x in (O/'short_queries.jsonl').read_text(encoding='utf8').splitlines()];assert len(saved)==1022;pos=0;enum_paths=0;invariant_fields=('paths','minimum_components','maximum_components','minimum_plaintext_length','maximum_plaintext_length','supported','readable_nonempty','unique_plaintext')
for i,text in enumerate(queries):
 results=[]
 for name,book in books.items():
  z,count=enumerate_graph(text,book);enum_paths+=count;assert saved[pos]==dict(query_index=i,book=name,result=z);pos+=1;results.append(z)
 assert all(results[0][k]==results[1][k] for k in invariant_fields)
longs=load(O/'long_queries.json');assert set(longs)=={'100','500'}
for key,z in longs.items():
 n=int(key);fibs=[1,1]
 while len(fibs)<=n:fibs.append(fibs[-1]+fibs[-2])
 states=[dict(paths=fibs[n-i],minimum_components=(n-i+1)//2,maximum_components=n-i,minimum_plaintext_length=(n-i+1)//2,maximum_plaintext_length=n-i,lexical_minimum='a'*(n-i),lexical_maximum='b'*((n-i)//2)+'a'*((n-i)%2)) for i in range(n+1)];forward=fibs[:n+1];edges=[]
 for i in range(n):
  edges.append(dict(start=i,end=i+1,plaintext='a',active=True))
  if i+2<=n:edges.append(dict(start=i,end=i+2,plaintext='b',active=True))
 expected=dict(ciphertext='x'*n,**states[0],supported=True,readable_nonempty=True,unique_plaintext=False,node_states=states,forward_path_counts=forward,edges=edges);assert z==expected and z['paths']>2**64
u=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf8').splitlines()];b=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf8').splitlines()];source=defaultdict(set)
for x in u:
 if x['active']:source[x['ciphertext']].add(x['plaintext'])
for x in b:
 if x['active'] and x['v2_safe']:source[x['ciphertext']].add(x['plaintext'])
cases=load('results/E203/v2/witnesses.json');w=load(O/'source_witnesses.json');assert len(w)==len(cases)==20;plan_count=0;witness_paths=0
for x,case in zip(w,cases):
 expected,count=enumerate_graph(case['ciphertext'],source);witness_paths+=count;checks=[]
 for alt in case['alternatives']:
  cursor=0;label=''
  for token in alt['plan']:
   end=cursor+len(token['ciphertext']);assert any(e['start']==cursor and e['end']==end and e['plaintext']==token['plaintext'] and e['active'] for e in expected['edges']);cursor=end;label+=token['plaintext']
  assert label==alt['plaintext'] and cursor==len(case['ciphertext']);checks.append(dict(plaintext=label,components=len(alt['plan']),full_path_present=True));plan_count+=1
 assert x==dict(case_index=case['case_index'],result=expected,known_source_plans=checks)
assert load(O/'summary.json')==dict(short_queries=1022,distinct_queries=511,bijection_invariant_pairs=511,long_queries=[100,500],source_witnesses=20,known_source_plans=plan_count,prediction_bijection_invariants_pass=True,all_known_source_plans_present=True,exponential_plaintext_sets_enumerated_by_production=False,new_native_or_corpus_exposure=False);prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=18,short_graphs=1022,complete_short_paths=enum_paths,long_exact_queries=2,source_witness_graphs=20,complete_witness_paths=witness_paths,known_source_plans=plan_count,all_edges_node_counts_bounds_extrema_exact=True,bijective_invariance_checks=511,independent_recursive_enumeration_and_long_recurrence=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start,new_native_or_corpus_exposure=False));print(load(O/'validation.json'))
