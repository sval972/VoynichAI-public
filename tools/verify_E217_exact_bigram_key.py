from pathlib import Path
from fractions import Fraction as F
from itertools import permutations,combinations,product
from collections import Counter
import sys,time,subprocess,random
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
O=Path('results/E217/v1');reg=load('data/metadata/E217_preregistration.json')
for p,h in {**reg['code'],**reg['inputs']}.items():assert sha(p)==h
assert sha(reg['protocol'])==reg['sha256'] and not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_exact_bigram_key'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 14 tests' in q.stderr
begin=time.perf_counter()
def weight(K,name):
 if name=='uniform':return [F(1)]*K,[[F(1)]*K for _ in range(K)]
 return [F(i+2,K+3) for i in range(K)],[[F(((i+3)*(j+5))%17+1,K+19) for j in range(K)] for i in range(K)]
def literal_score(streams,key,a,b):
 score=F(1)
 for stream in streams:
  text=[key[i] for i in stream]
  if text:score*=a[text[0]]
  for x,y in zip(text,text[1:]):score*=b[x][y]
 return score
singles=[list(z) for n in range(5) for z in product(range(3),repeat=n)];tiny=[[]]+[[i] for i in range(3)];queries=[[s] for s in singles]+[[a,b] for a in tiny for b in tiny];keys=list(permutations(range(3)));pairset=list(combinations(range(3),2));scorecache={}
for name in ('uniform','rational'):
 a,b=weight(3,name)
 for qi,streams in enumerate(queries):
  for key in keys:scorecache[name,qi,key]=literal_score(streams,key,a,b)
small=load(O/'small_ratios.json');assert len(small)==4932
for z in small:
 key=tuple(z['key']);x,y=z['pair'];new=list(key);new[x],new[y]=new[y],new[x];ratio=scorecache[z['profile'],z['query'],tuple(new)]/scorecache[z['profile'],z['query'],key];assert z['ratio']==serialize(ratio)
search=load(O/'searches.json');assert len(search)==1644;out=[]
for z in search:
 name,qi=z['profile'],z['query'];scores={k:scorecache[name,qi,k] for k in keys};key=tuple(z['initial']);trajectory=[dict(key=list(key),ratio=[1,1],pair=None)];seen={key}
 while True:
  candidates=[]
  for x,y in pairset:
   new=list(key);new[x],new[y]=new[y],new[x];new=tuple(new)
   if scores[new]>scores[key]:candidates.append((scores[new],(x,y),new))
  if not candidates:break
  best=max(t[0] for t in candidates);selected=min((t for t in candidates if t[0]==best),key=lambda t:t[1]);new=selected[2];assert new not in seen;seen.add(new);trajectory.append(dict(key=list(new),ratio=serialize(scores[new]/scores[key]),pair=list(selected[1])));key=new
  assert len(trajectory)<=6
 expected=dict(key=list(key),converged=True,trajectory=trajectory,score=serialize(scores[key]));assert z['result']==expected
 maximum=max(scores.values());winners=[list(k) for k in keys if scores[k]==maximum];out.append(dict(profile=name,query=qi,initial=z['initial'],endpoint=list(key),local_maximum=True,global_maximum=scores[key]==maximum,global_maximizing_keys=winners,objective_has_ties=len(winners)>1))
large=[]
for seed in range(217003,217015):
 rng=random.Random(seed);large.append([[rng.randrange(23) for i in range(n)] for n in (37,57,83)])
a,b=weight(23,'rational');rows=load(O/'large_ratios.json');assert len(rows)==24288;keycache={};oldcache={}
for z in rows:
 qi,seed=z['query'],z['seed'];pair=tuple(z['pair']);assert pair in list(combinations(range(23),2))
 if seed not in keycache:
  k=list(range(23));random.Random(seed).shuffle(k);keycache[seed]=k
 key=keycache[seed];new=list(key);x,y=pair;new[x],new[y]=new[y],new[x]
 if (qi,seed) not in oldcache:oldcache[qi,seed]=literal_score(large[qi],key,a,b)
 ratio=literal_score(large[qi],new,a,b)/oldcache[qi,seed];assert z['ratio']==serialize(ratio)
 if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(stage='large',gates_not_scored=True));sys.exit(2)
assert len({(z['query'],z['seed'],tuple(z['pair'])) for z in rows})==24288
prior=prior_checks();dump(O/'search_global_diagnostics.json',out);dump(O/'summary.json',dict(gates=dict(small_ratios_exact=True,large_ratios_exact=True,accepted_moves_strict=True,no_repeated_search_keys=True,all_converged_local_optima=True,boundaries_count_exact=True),joint_mathematical_qualification=True,small_ratios=4932,large_ratios=24288,searches=1644,global_endpoint_failures=sum(not z['global_maximum'] for z in out),globally_tied_objectives=sum(z['objective_has_ties'] for z in out),source_free=True,no_true_encryption_key_or_translation_claim=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=14,independent_literal_scores_and_fullkey_enumeration=True,shared_production_kernel=False,small_ratios=4932,large_ratios=24288,searches_allfields_exact=1644,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'),flush=True)