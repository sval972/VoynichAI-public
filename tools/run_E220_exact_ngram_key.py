from pathlib import Path
from fractions import Fraction as F
from itertools import product, permutations, combinations
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.run_E217_exact_bigram_key import small_queries,large_queries
from src.statistics.exact_ngram_key import ExactNgramKey,count_streams

def weights(K,order,profile):
    out={}
    for n in range(1,order+1):
        for t in product(range(K),repeat=n):
            if profile=='uniform':out[t]=F(1)
            elif n==1:out[t]=F(t[0]+2,K+3)
            elif n==2:out[t]=F(((t[0]+3)*(t[1]+5))%17+1,K+19)
            else:out[t]=F(((t[0]+2)*(t[1]+3)*(t[2]+5))%19+1,K+23)
    return out

if __name__=='__main__':
    O=Path('results/E220/v1');reg=load('data/metadata/E220_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    assert not (O/'small_ratios.json').exists();begin=time.perf_counter();ratios=[];searches=[]
    for order in (2,3):
        for profile in ('uniform','rational'):
            w=weights(3,order,profile)
            for qi,streams in enumerate(small_queries()):
                g=ExactNgramKey(count_streams(streams,3,order),w,3,order)
                for key in permutations(range(3)):
                    for a,b in combinations(range(3),2):ratios.append(dict(order=order,profile=profile,query=qi,key=list(key),pair=[a,b],ratio=serialize(g.swap_ratio(key,a,b))))
                    searches.append(dict(order=order,profile=profile,query=qi,initial=list(key),result=serialize(g.search(key))))
    assert len(ratios)==9864 and len(searches)==3288;dump(O/'small_ratios.json',ratios);dump(O/'searches.json',searches)
    large=[]
    import random
    for order in (2,3):
        w=weights(23,order,'rational')
        for qi,streams in enumerate(large_queries()):
            g=ExactNgramKey(count_streams(streams,23,order),w,23,order)
            for seed in range(217101,217109):
                key=list(range(23));random.Random(seed).shuffle(key)
                for a,b in combinations(range(23),2):large.append(dict(order=order,query=qi,seed=seed,pair=[a,b],ratio=serialize(g.swap_ratio(key,a,b))))
            dump(O/'progress.json',dict(order=order,query=qi+1,large_ratios=len(large),seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
            if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(stage='large',gates_not_scored=True));sys.exit(2)
    assert len(large)==48576;dump(O/'large_ratios.json',large);dump(O/'execution.json',dict(small_ratios=9864,searches=3288,large_ratios=48576,seconds=time.perf_counter()-begin,source_free=True))
