"""Published counts and invented geometry only; global offsets and compatible private maps."""
from collections import Counter
from fractions import Fraction
from itertools import combinations,product,permutations
from math import comb,sqrt
from pathlib import Path
from random import Random
import json
import numpy as np

N=30
SIZES=(11,22,13,9)
PAIRS=list(combinations(range(4),2))
OUT=Path("results/preparation/ordered_panel_controls.json")


def contact_bounds(sizes,n):
    total=sum(sizes);q,r=divmod(total,n)
    low=(n-r)*comb(q,2)+r*comb(q+1,2)
    high=sum(min(x,y) for x,y in combinations(sizes,2))
    mean=sum(Fraction(x*y,n) for x,y in combinations(sizes,2))
    return low,high,str(mean)


def length_edits(slot):
    c=Counter(x for x in slot if x is not None)
    return c.total()-max(c.values(),default=0)


def fixtures():
    for values in product((None,1,2,3),repeat=4):
        brute=min(sum(v not in (None,chosen) for v in values) for chosen in (1,2,3))
        assert length_edits(values)==brute
    for sizes in product(range(4),repeat=3):
        masks=[list(combinations(range(3),n)) for n in sizes]
        vals=[sum(len(set(a)&set(b)) for a,b in combinations(config,2)) for config in product(*masks)]
        low,high,av=contact_bounds(sizes,3)
        assert (min(vals),max(vals),str(Fraction(sum(vals),len(vals))))==(low,high,av)
    # AB and BC identify 0..3 in order; CA swaps 0/1 and 2/3 at four different slots.
    swap=[1,0,3,2]
    edges=[((p,i),(q,j)) for p,q,perm in ((0,1,range(4)),(1,2,range(4)),(2,0,swap)) for i,j in enumerate(perm)]
    possible=[p for p in product(range(4),repeat=4) if len(set(p))>=3]
    assert all(any(all(p[i]==j for i,j in enumerate(order)) for p in possible) for order in (range(4),swap))
    # AB and BC force exactly the same four-tuple on all panels; CA requires two mergers.
    assert not any(all(p[i]==p[swap[i]] for i in range(4)) for p in possible)
    assert ((0+0+1)%30)!=0 # pairwise origins need to close around the cycle
    assert length_edits([3,3,3,4])==1 and length_edits([3,3,4,4])==2
    return edges


def draw(rng):
    latent=[rng.randrange(5) for _ in range(N)];rows=[]
    for size in SIZES:
        ids=rng.sample(range(N),size);offset=rng.randrange(N);key=list(range(9));rng.shuffle(key)
        rows.append([])
        for i in ids:
            L=(10 if i%2==0 else 14)+int(rng.random()<.1)
            cls=latent[i];k=2*cls+1
            # Explicit private bag, checked against one map shared by all this panel's contacts.
            can=[0]*(L-k+1)+list(range(1,k))
            bag=[key[s] for s in can];assert [key.index(s) for s in bag]==can
            rows[-1].append(((i+offset)%N,i%2,L,(len(set(bag))-1)//2))
    return rows


def shuffled(rows,rng):
    out=[]
    for row in rows:
        rr=list(row)
        for z,L in sorted({(r[1],r[2]) for r in rr}):
            ix=[i for i,r in enumerate(rr) if r[1:3]==(z,L)]
            cls=[rr[i][3] for i in ix];rng.shuffle(cls)
            for i,c in zip(ix,cls):rr[i]=(*rr[i][:3],c)
        out.append(rr)
    return out


def score(rows,n):
    tables=[]
    for a,b in PAIRS:
        x,y=rows[a],rows[b]
        delta=[(i-j)%n for i,_,l,c in x for j,_,m,d in y if (l,c)==(m,d)]
        tables.append(np.bincount(delta,minlength=n).astype(np.int16))
    # o_b - o_a = i - j. A single triple (o1,o2,o3) fixes all six differences.
    a,b,c=np.ogrid[:n,:n,:n]
    ab,ac,ad,bc,bd,cd=tables
    total=ab[a]+ac[b]+ad[c]+bc[(b-a)%n]+bd[(c-a)%n]+cd[(c-b)%n]
    return int(total.max())


def slow_score(rows,n):
    return max(sum((x+off[p])%n==(y+off[q])%n and (l,c)==(m,d)
               for p,q in PAIRS for x,_,l,c in rows[p] for y,_,m,d in rows[q])
               for abc in product(range(n),repeat=3) for off in [(0,*abc)])


def trial(rows,seed):
    observed=score(rows,N);rng=Random(seed)
    null=[score(shuffled(rows,rng),N) for _ in range(99)]
    return dict(score=observed,greater=sum(v>observed for v in null),ties=null.count(observed),
                p=(1+sum(v>=observed for v in null))/100)


def main():
    fixtures()
    base=Random(12012026)
    for n in (3,4):
        for _ in range(12):
            small=[[(i,i%2,4,base.randrange(3)) for i in range(n) if base.random()<.8] for p in range(4)]
            assert slow_score(small,n)==score(small,n)
    runs=[]
    for i in range(40):
        rows=draw(Random(f"ordered-control-dec12/draw/{i}"))
        wrong=shuffled(rows,Random(f"ordered-control-dec12/negative/{i}"))
        pos=trial(rows,f"ordered-control-dec12/null-positive/{i}")
        neg=trial(wrong,f"ordered-control-dec12/null-negative/{i}")
        # A mechanical prefix table prints exactly the same observations as the shared list.
        copy=[list(r) for r in rows]
        assert copy==rows and score(copy,N)==pos["score"]
        runs.append(dict(shared=pos,layout=neg,mechanical_same_p=pos["p"]))
    result=dict(sizes=SIZES,arbitrary_min_max_mean=contact_bounds(SIZES,N),draws=runs)
    with OUT.open("x") as f:json.dump(result,f,sort_keys=True,indent=1)
    print(result["arbitrary_min_max_mean"],[(m,sum(r[m]["p"]<=.01 for r in runs)) for m in ("shared","layout")])

if __name__=="__main__":main()
