from pathlib import Path
from fractions import Fraction as F
from itertools import permutations,combinations,product
import sys,time,random,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.run_E211_context_graph import serialize
O=Path('results/E220/v1');reg=load('data/metadata/E220_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_exact_ngram_key'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 20 tests' in q.stderr
begin=time.perf_counter()
def literal(streams,key,K,order,profile):
    def weight(t):
        if profile=='uniform':return F(1)
        if len(t)==1:return F(t[0]+2,K+3)
        if len(t)==2:return F(((t[0]+3)*(t[1]+5))%17+1,K+19)
        return F(((t[0]+2)*(t[1]+3)*(t[2]+5))%19+1,K+23)
    score=F(1)
    for s in streams:
        text=[key[i] for i in s]
        for i in range(len(text)):
            # Direct causal Markov factors, independent of sparse count construction.
            lo=max(0,i-order+1)
            score*=weight(tuple(text[lo:i+1]))
    return score
singles=[list(s) for n in range(5) for s in product(range(3),repeat=n)]
tiny=[[]]+[[i] for i in range(3)];queries=[[s] for s in singles]+[[a,b] for a in tiny for b in tiny]
keys=list(permutations(range(3)));pairs=list(combinations(range(3),2));cache={}
for order in (2,3):
    for profile in ('uniform','rational'):
        for qi,streams in enumerate(queries):
            for key in keys:cache[order,profile,qi,key]=literal(streams,key,3,order,profile)
small=load(O/'small_ratios.json');assert len(small)==9864
for z in small:
    key=tuple(z['key']);new=list(key);a,b=z['pair'];new[a],new[b]=new[b],new[a]
    assert z['ratio']==serialize(cache[z['order'],z['profile'],z['query'],tuple(new)]/cache[z['order'],z['profile'],z['query'],key])
out=[];searches=load(O/'searches.json');assert len(searches)==3288
for z in searches:
    order,profile,qi=z['order'],z['profile'],z['query'];scores={k:cache[order,profile,qi,k] for k in keys};key=tuple(z['initial']);seen={key};trajectory=[dict(key=list(key),ratio=[1,1],pair=None)]
    while True:
        choices=[]
        for a,b in pairs:
            new=list(key);new[a],new[b]=new[b],new[a];new=tuple(new)
            if scores[new]>scores[key]:choices.append((scores[new],(a,b),new))
        if not choices:break
        best=max(t[0] for t in choices);selected=min((t for t in choices if t[0]==best),key=lambda t:t[1]);new=selected[2]
        assert new not in seen;seen.add(new);trajectory.append(dict(key=list(new),ratio=serialize(scores[new]/scores[key]),pair=list(selected[1])));key=new
    assert z['result']==dict(key=list(key),converged=True,trajectory=trajectory,score=serialize(scores[key]))
    maximum=max(scores.values());winners=[list(k) for k in keys if scores[k]==maximum]
    out.append(dict(order=order,profile=profile,query=qi,initial=z['initial'],endpoint=list(key),global_maximum=scores[key]==maximum,global_maximizing_keys=winners))
# Bit-exact archived E217 agreement, without importing either search implementation.
assert [{k:v for k,v in z.items() if k!='order'} for z in small if z['order']==2]==load('results/E217/v1/small_ratios.json')
assert [{k:v for k,v in z.items() if k!='order'} for z in searches if z['order']==2]==load('results/E217/v1/searches.json')
largestreams=[]
for seed in range(217003,217015):
    rng=random.Random(seed);largestreams.append([[rng.randrange(23) for _ in range(n)] for n in (37,57,83)])
keycache={};oldcache={};large=load(O/'large_ratios.json');assert len(large)==48576
for z in large:
    order,qi,seed=z['order'],z['query'],z['seed']
    if seed not in keycache:
        k=list(range(23));random.Random(seed).shuffle(k);keycache[seed]=k
    key=keycache[seed];new=list(key);a,b=z['pair'];new[a],new[b]=new[b],new[a]
    if (order,qi,seed) not in oldcache:oldcache[order,qi,seed]=literal(largestreams[qi],key,23,order,'rational')
    assert z['ratio']==serialize(literal(largestreams[qi],new,23,order,'rational')/oldcache[order,qi,seed])
    if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(stage='large',gates_not_scored=True));sys.exit(2)
assert len({(z['order'],z['query'],z['seed'],tuple(z['pair'])) for z in large})==48576
assert [{k:v for k,v in z.items() if k!='order'} for z in large if z['order']==2]==load('results/E217/v1/large_ratios.json')
prior=prior_checks();dump(O/'search_global_diagnostics.json',out)
gates=dict(small_ratios_exact=True,large_ratios_exact=True,small_searches_exact=True,strict_moves_local_endpoints=True,prefix_boundary_exact=True,order2_archived_E217_exact=True)
dump(O/'summary.json',dict(gates=gates,joint_mathematical_qualification=all(gates.values()),small_ratios=9864,large_ratios=48576,searches=3288,global_endpoint_failures_by_order={str(o):sum(not z['global_maximum'] for z in out if z['order']==o) for o in (2,3)},globally_tied_records_by_order={str(o):sum(len(z['global_maximizing_keys'])>1 for z in out if z['order']==o) for o in (2,3)},source_free=True))
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=20,independent_literal_positions_and_exhaustive_small_search=True,production_kernel_imported=False,small_ratios=9864,large_ratios=48576,searches=3288,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'),flush=True)
