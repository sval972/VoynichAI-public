"""One-side conditional row-sum checks on inventions and optional pinned count margins."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb, prod, log2
import sys


def design(rows):
    # rows are (A row, B row, target bit) for discordances only.
    dp=Counter({(0,0):1})
    for a,b,t in rows:
        assert a!=b and t in (0,1)
        out=Counter()
        for (total,score),n in dp.items():
            out[total+a,score+(2*t-1)] += n
            out[total+b,score-(2*t-1)] += n
        dp=out
    return dp


def reference(rows, total):
    d=Counter({s:v for (u,s),v in design(rows).items() if u==total})
    assert d
    return {s:F(v,d.total()) for s,v in d.items()}


def direct(rows, odds):
    # Condition independent raw bits on exactly one one per pair, then on row sum.
    table=defaultdict(Counter)
    for tape in product((0,1),repeat=2*len(rows)):
        if any(x==y for x,y in zip(tape[::2],tape[1::2])):
            continue
        score=total=0
        mass=F(1)
        for k,(a,b,t) in enumerate(rows):
            u,v=tape[2*k:2*k+2]
            score+=int(t==u)-int(t==v)
            total+=a*u+b*v
            for r,z in ((a,u),(b,v)):
                o=odds(k,r)
                mass*=F(o if z else 1,1+o)
        table[total][score]+=mass
    return {k:{j:F(v,vals.total()) for j,v in vals.items()} for k,vals in table.items()}


def check():
    # All directions, bits and combinations of three possible distances.
    for gaps in product((2,4,6),repeat=3):
        for turns in product((0,1), repeat=3):
            for target in product((0,1), repeat=3):
                rows=[]
                for j,(gap,turn,t) in enumerate(zip(gaps,turns,target)):
                    a=1+10*j
                    rows.append((a+gap,a,t) if turn else (a,a+gap,t))
                raw=direct(rows,lambda k,r:F(k+1,3)*F(3,2)**r)
                assert sum(design(rows).values())==8
                assert all(reference(rows,k)==v for k,v in raw.items())
    assert reference([],0)=={0:1}
    assert reference([(2,6,1)],6)=={-1:1}
    # Every subset sum unique, even though all predictors differ.
    assert len(design([(1,3,0),(7,11,1),(14,22,1)]))==8
    assert all(v==1 for v in Counter(k for k,_ in design([(1,3,0),(7,11,1),(14,22,1)])).values())
    # No equal gaps, 4+6=10 gives two orientations.
    assert reference([(2,6,0),(9,15,0),(20,30,1)],41)=={-3:F(1,2),3:F(1,2)}
    # Equidistant pairs on opposite sides of the SAME break after row 8.
    mirrored=[(3,11,0),(14,6,1)]
    assert reference(mirrored,17)=={0:1}
    assert reference(mirrored,25)=={2:1}
    assert direct(mirrored,lambda k,r:4 if r>8 else 1)[17]=={0:1}
    # Equal distances across two different boundaries. T on 6 and 18 respectively.
    rows=[(3,9,0),(15,21,1)]
    assert reference(rows,24)=={-2:F(1,2),2:F(1,2)}
    assert direct(rows,lambda k,r:4 if r>7 else 1)[24][2]==F(4,5)
    assert direct(rows,lambda k,r:r*r)[24][2]==F(225,274)
    # Shared schedule: identical marginal fair bits but only two orientations survive.
    six=[(3+12*j,9+12*j,int(j>=3)) for j in range(6)]
    total=sum(a for a,b,t in six)+18
    assert reference(six,total)[6]==F(1,20)
    for coin in (0,1):
        values=[coin ^ t for _,_,t in six] # positive at A iff value=1
        assert sum(a if v else b for v,(a,b,t) in zip(values,six))==total
        assert sum((2*t-1)*(2*v-1) for v,(_,_,t) in zip(values,six))==6-12*coin
    # Opposing slopes do not cancel by conditioning on a global sum.
    assert direct(rows,lambda k,r:2**r if k==0 else 1)[24][2]==F(64,65)
    print("1728 product-logit checks and adversarial layouts passed")


def counts():
    # Reuse only the already audited per-page summary reader. No roster execution.
    import runpy
    from pathlib import Path
    from hashlib import sha256
    path=Path(__file__).with_name("paragraph_page_ceilings.py")
    assert sha256(path.read_bytes()).hexdigest()=="e3e0440eb59d6a6b6c5357cf722201ed6e76d1015a96792c1b4a137b1b147d02"
    pages=runpy.run_path(str(path))["summary"]()
    for w,expected in (("ZL",(128,40,24)),("IT",(472,64,34))):
        sizes=[n for n in pages[w] if n]
        N,b,odd=sum(sizes),len(sizes),sum(n%2 for n in sizes)
        assert (N,b,odd)==expected
        pairs=sum(n//2 for n in sizes)
        assert 2*pairs==N-odd
        max_states=prod(comb(n,n//2) for n in sizes)
        print(w,"singletons",sizes.count(1),"sites on multi",N-sizes.count(1),
              "disjoint pairs",pairs,"same-side candidate pairs",sum(comb(n,2) for n in sizes),
              "degrees",N-b,"log2 upper",log2(max_states),
              "max dimension checksum",sum(n-1 for n in sizes))
        assert max_states<=2**(N-b)


if __name__=="__main__":
    if sys.argv[1:]==["counts"]:
        counts()
    else:
        assert len(sys.argv)==1
        check()
