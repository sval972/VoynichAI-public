from collections import Counter
from itertools import combinations,product
from fractions import Fraction
from src.statistics import two_choice_coverage as model


def star(k):
    center,leaf=(("aab","aa"),("abb","bb"),("cab","cb"),("abd","ad"))[k]
    return Counter({("ab",center):1,(leaf,center):1})


def test_disjoint_path_bound_and_witness():
    rows=[(f"g{g}",star(k),star(k)) for g in range(4) for k in range(3)]
    r=model.fit(rows)
    assert r["status"]=="TWO_CHOICE_NINETY_EXCLUDED"
    assert r["cases"]["FULL"]["mandatory_loss"]==4
    assert r["losses"]==[4,4]
    for c in r["cases"].values():assert Fraction(*c["worst_loss"])==Fraction(1,6)


def test_rare_extra_labels_can_still_pass():
    rows=[(f"g{g}",star(k),star(k)) for g in range(4) for k in [0]*8+[1]*8+[2,3]]
    r=model.fit(rows,True)
    assert r["status"]=="UNIVERSAL_TWO_CHOICE_NINETY"
    assert r["cases"]["FULL"]["mandatory_loss"]>0
    assert all(len(t)<=2 for t in r["table"].values())


def test_exact_record_mixing_against_direct_worlds():
    rows=[("g0",{},{}),("g1",{},{}),("g1",{},{}),("g2",{},{})]
    costs=[((1,3),(0,2)),((0,4),(1,5)),((2,7),(2,6)),((0,2),(0,3))]
    cases=model.cases(rows,costs,[])
    for omit,case in cases.items():
        worlds=product(*(r for (g,_,_),r in zip(rows,costs) if g!=omit))
        ratios=[Fraction(sum(t[0] for t in w),sum(t[1] for t in w)) for w in worlds]
        assert Fraction(*case["worst_loss"])==max(ratios) and Fraction(*case["best_loss"])==min(ratios)
