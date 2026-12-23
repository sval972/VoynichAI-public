from itertools import combinations_with_replacement, permutations, product
from collections import Counter
import random
from tools.private_list_solver import solve
from tools.private_list_audit import verify

def compact(panels):
    result=[]
    for p in panels:
        names=sorted({i for w in p for i in w})
        result.append([[names.index(i) for i in w] for w in p])
    return result

def fixtures():
    tiny=0
    forms=[[0,0],[0,1],[1,1],[0],[1]]
    for x,y in product(combinations_with_replacement(forms,2),repeat=2):
        panels=compact([x,y])
        exact=min((Counter(tuple(w) for w in x)|Counter(tuple(sorted(k[i] for i in w)) for w in y)).total()
                  for k in permutations(range(2)))
        r=solve(panels,2)
        verify(panels,r,2)
        assert r['interval'][0]<=exact<=r['interval'][1]
        if r['decision']=='constructed':assert exact==2
        if r['decision']=='excluded':assert exact>2
        tiny+=1
    sizes=[8,6,5,18,11,22,13,9];rng=random.Random(462)
    # All ranks have different frequencies. Repeated bags occupy different
    # slots. Key and slot order randomized separately on every panel.
    items=[[0]*(1+i%3)+[1]*(1+i%2)+[2]*(i%2) for i in range(30)]
    panels=[]
    for n in sizes:
        k=rng.sample(range(3),3);ids=rng.sample(range(30),n)
        panels.append([[k[s] for s in reversed(items[i])] for i in ids])
    pos=compact(panels);p=solve(pos);assert verify(pos,p)=='constructed'
    neg=[[[0,1]]*n for n in sizes];neg[3]=[[2*i,2*i+1] for i in range(18)]
    # Deliberate budget exhaustion before the pair stage. All bags have
    # identical profiles, but only one disjoint pair can actually match.
    neg=compact(neg);q=solve(neg);assert verify(neg,q)=='excluded' and q['histogram']==22
    u=solve(neg,work=False);assert verify(neg,u)=='unresolved'
    # Independent verifier must reject a fabricated bound and a non-bijection.
    from copy import deepcopy
    for broken,change in [(deepcopy(p),0),(deepcopy(q),1)]:
        if change:broken['pair_proofs'][0]['upper']+=1
        else:broken['construction']['maps'][0]=[0]*len(broken['construction']['maps'][0])
        try:verify(neg if change else pos,broken)
        except AssertionError:pass
        else:raise AssertionError('accepted corrupted evidence')
    return dict(tiny=tiny,sizes=sizes,constructed=p['interval'],excluded=q['interval'],interrupted=u['interval'])

if __name__=='__main__':print(fixtures())
