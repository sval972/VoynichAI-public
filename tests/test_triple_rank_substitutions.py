from collections import Counter
from fractions import Fraction
from itertools import permutations
import numpy as np
from src.statistics import triple_rank_substitutions as t


def test_exact_small_shuffle():
    a=("aaa","xxy","bb")
    b=("aab","xxx","bb")
    c=("aab","xxy","bc")
    d=("ccc","yxy","ba")
    rows=[[a,b],[c,d]]
    words=[a,b,c,d]
    rel=t.matrix(words,True)
    assert np.array_equal(rel,t.matrix(words,False))
    assert int(rel[0,1])==3 and int(rel[0,2])==5 and int(rel[1,2])==6
    brute=Counter()
    for first in permutations((0,2)):
        for final in permutations((1,3)):
            for i,j in zip(first,final):
                brute[int(rel[i,j])]+=1
    for audit in (False,True):
        row=t.page(rows,"q","WIDTH",audit,draws=9)
        assert [Fraction(x) for x in row["expected"]]==[Fraction(brute[k],4) for k in range(8)]
        assert row["draws"].sum(axis=1).tolist()==[2]*9
    constant=t.page([[a,a]],"q","ENDS",False,draws=7)
    assert constant["draws"][:,0].tolist()==[1]*7


def test_drop_mask_and_rank_ambiguity_before_body():
    page,locus=t.MASKED
    split={"f111":dict(split="train",pages=[page])}
    frames=[dict(page=page,locus=locus,group="f111"),dict(page=page,locus=page+".15",group="f111",text="aa ab")]
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=frames) for v in t.VIEWS[:2]})
    ledger=[dict(key=t.MASKED,group="f111",disposition="ACCEPT"),dict(key=[page,page+".15"],group="f111",disposition="ACCEPT",words=["A"])]
    pages,dispositions,meta=t.project(ledger,profile,split,True)
    assert not pages and dispositions=={"masked":1,"unequal_counts":1}
    split["f111"]["split"]="val"
    import pytest
    with pytest.raises(AssertionError):
        t.project(ledger,profile,split,True)
