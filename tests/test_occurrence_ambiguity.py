from collections import Counter
from fractions import Fraction
from itertools import combinations,product
from src.statistics import occurrence_ambiguity as study


def solve(graphs,audit=False):
    return study.panel([(str(i),Counter(g)) for i,g in enumerate(graphs)],audit,lambda *_:None)


def test_single_double_and_forced_three():
    path=[("a","aa"),("aa","aaa"),("aaa","aaaa")]
    for audit in (False,True):
        r=solve([{e:1 for e in path[:2]}],audit)
        assert (r["lower"],r["upper"],r["occurrence_loss"])==(1,1,0)
        r=solve([{e:1} for e in path],audit)
        assert (r["lower"],r["upper"],r["occurrence_loss"])==(2,2,0)
        stars=[{("ab",b):1,(v,b):1} for b,v in (("aab","aa"),("abb","bb"),("cab","cb"))]
        r=solve(stars,audit)
        assert (r["lower"],r["upper"],r["occurrence_loss"])==(3,3,0)


def test_local_occurrence_conflict_and_exhaustive_integrality():
    words=("a","aa","aa","aaa","aaaa")
    edges=Counter()
    for a,b in combinations(words,2):
        if len(b)==len(a)+1:edges[a,b]+=1
    r=solve([edges])
    labels=[[v for v in set(words) if abs(len(w)-len(v))<=1] for w in words]
    best=min(sum(1 for i,j in combinations(range(len(words)),2)
                 if len(words[j])-len(words[i])==1 and c[i]!=c[j]) for c in product(*labels))
    assert best==r["occurrence_loss"]==1
    assert r["lower"]==r["upper"]==1


def test_symmetric_sat_capacity_and_local_disjunctions():
    opts=[((("x","a"),),),( (("x","b"),), (("x","c"),) ),((("x","d"),),)]
    assert study.lookup_solution(opts,2)[1] is None
    assert study.lookup_solution(opts,3)[1] is not None
    c=[{"a","b"},{"b","c"},{"a","c"}]
    assert len(study.hit(c)[0])==2


def test_mixed_fraction_extremes():
    cases=[((2,4),(0,2)),((0,2),(1,3)),((0,0),(2,2))]
    vals=[Fraction(sum(a for a,b in t),sum(b for a,b in t)) for t in product(*cases)]
    for fn in (min,max):
        assert Fraction(*study.fractions(cases,fn))==fn(vals)
