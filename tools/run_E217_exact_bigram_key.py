from pathlib import Path
from fractions import Fraction as F
from itertools import permutations,product,combinations
import sys,time,random
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from src.statistics.exact_bigram_key import ExactBigramKey,count_streams

def profiles(K):
 return [('uniform',[F(1)]*K,[[F(1)]*K for _ in range(K)]),('rational',[F(i+2,K+3) for i in range(K)],[[F(((i+3)*(j+5))%17+1,K+19) for j in range(K)] for i in range(K)])]
def small_queries():
 singles=[list(s) for n in range(5) for s in product(range(3),repeat=n)];tiny=[[]]+[[i] for i in range(3)];return [[s] for s in singles]+[[a,b] for a in tiny for b in tiny]
def large_queries():
 out=[]
 for seed in range(217003,217015):
  rng=random.Random(seed);out.append([ [rng.randrange(23) for i in range(n)] for n in (37,57,83)])
 return out
if __name__=='__main__':
 O=Path('results/E217/v1');reg=load('data/metadata/E217_preregistration.json')
 for p,h in {**reg['code'],**reg['inputs']}.items():assert sha(p)==h
 assert sha(reg['protocol'])==reg['sha256'] and not (O/'small_ratios.json').exists()
 start=time.perf_counter();ratios=[];search=[]
 for name,a,b in profiles(3):
  for qi,streams in enumerate(small_queries()):
   g=ExactBigramKey(count_streams(streams,3),a,b)
   for key in permutations(range(3)):
    for x,y in combinations(range(3),2):ratios.append(dict(profile=name,query=qi,key=list(key),pair=[x,y],ratio=serialize(g.swap_ratio(key,x,y))))
    search.append(dict(profile=name,query=qi,initial=list(key),result=serialize(g.search(key,100))))
 assert len(ratios)==4932 and len(search)==1644;dump(O/'small_ratios.json',ratios);dump(O/'searches.json',search)
 large=[]
 for qi,streams in enumerate(large_queries()):
  g=ExactBigramKey(count_streams(streams,23),*profiles(23)[1][1:])
  for seed in range(217101,217109):
   key=list(range(23));random.Random(seed).shuffle(key)
   for x,y in combinations(range(23),2):large.append(dict(query=qi,seed=seed,pair=[x,y],ratio=serialize(g.swap_ratio(key,x,y))))
  dump(O/'progress.json',dict(large_queries=qi+1,large_ratios=len(large),seconds=time.perf_counter()-start));print(load(O/'progress.json'),flush=True)
  if time.perf_counter()-start>1200:dump(O/'incomplete.json',dict(stage='large',rows=len(large),gates_not_scored=True));sys.exit(2)
 assert len(large)==24288;dump(O/'large_ratios.json',large);dump(O/'execution.json',dict(small_ratios=4932,large_ratios=24288,searches=1644,seconds=time.perf_counter()-start,source_free=True));print(load(O/'execution.json'),flush=True)