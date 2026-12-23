from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import isclose

from src.statistics import indel_partners as model


def test_legal_allocation_against_labeled_permutations_in_both_orientations():
    observed=Counter({("a","ab"):2,("a","ba"):1,("b","ba"):2,("a","az"):1})
    slots=[a for (a,b),n in observed.items() for _ in range(n)]
    longer=[b for (a,b),n in observed.items() for _ in range(n)]
    tables=[]
    for order in set(permutations(longer)):
        pairs=list(zip(slots,order))
        if all(a in b for a,b in pairs):tables.append(Counter(pairs))
    means,cert=model.exact.margins(observed)
    assert (means,cert)==model.exact.margins(observed,True)
    assert means=={e:Fraction(sum(t[e] for t in tables),len(tables)) for e in means}
    assert cert["minimum_overlap"]==min(sum(min(n,t[e]) for e,n in observed.items()) for t in tables)
    assert ("b","ab") in means and ("b","az") not in means


def test_disconnected_forced_edges_and_word_roles():
    book=Counter({("a","aa"):2,("aa","aaa"):3,("p","pp"):4})
    means,cert=model.exact.margins(book)
    assert means==book and cert["minimum_overlap"]==cert["total"]==9
    assert len(cert["components"])==3


def test_productive_ambiguity_unseen_and_all_laws_normalize():
    book=Counter({("aa","aaa"):4,("ab","abc"):1,("a","ab"):2,("b","ba"):2})
    learned,_=model.fit(book,False)
    audit,_=model.fit(book,True)
    assert learned==audit
    for x in ["aa","a","qqp"]:
        p=model.predictions(x,learned)
        assert all(isclose(sum(row[j] for row in p.values()),1,abs_tol=1e-12) for j in range(3))
        if x=="qqp":assert all(q==a==b for q,a,b in p.values())
    assert learned["used"]["a","a"]>=Fraction(4,3)


def test_same_margins_different_pairs_and_guarded_empty_support():
    a=Counter({("a","ab"):5,("b","ba"):5})
    b=Counter({("a","ba"):5,("b","ab"):5})
    ea,ca=model.exact.margins(a);eb,cb=model.exact.margins(b)
    assert ea==eb and ca["minimum_overlap"]==cb["minimum_overlap"]==0
    assert all(n==Fraction(5,2) for n in ea.values())
    empty={"g":dict(count=0,vectors=0,outcomes=0,bits={m:0 for m in model.MODELS})}
    assert model.assess(empty)["status"]=="INSUFFICIENT_PARTNER_DISCRIMINATION"


def test_primary_directions_and_equivalence_require_supported_responsive_events():
    for delta,expected in ((.4,"POSITIVE"),(-.4,"NEGATIVE"),(.01,"EQUIVALENT")):
        gs={str(i):dict(count=5,vectors=5,outcomes=5,bits=dict(PAIR=5*delta,RECOMB=0,BASE=0)) for i in range(20)}
        assert model.assess(gs)["status"]==expected
