from collections import Counter
from fractions import Fraction
from itertools import combinations,permutations,product
from src.statistics import local_conflict_chance as study


def test_hypergeometric_joint_presence_against_labeled_allocations():
    books={0:(4,Counter("aabb")),1:(4,Counter("acdf"))}
    slots={0:2,1:3}
    samples=[set(x+y) for x in combinations("aabb",2) for y in combinations("acdf",3)]
    for e in (("a","b","c"),("a","b","c","d"),("a","b","c","z")):
        expected=Fraction(sum(s.issuperset(e) for s in samples),len(samples))
        for audit in (False,True):assert study.present_probability(e,study.absence_calculator(books,slots,audit))==expected


def test_single_page_chain_probability_and_expected_wedges():
    words=[[("p"+"a"*k+"p") if k<4 else ("p"+"b"*k+"p") for k in range(1,5)],
           [("p"+"b"*k+"p") if k<4 else ("p"+"a"*k+"p") for k in range(1,5)]]
    out=study.page(words,"ENDS",123,False)
    assert out==study.page(words,"ENDS",123,True)
    assert out["observed"]==[2,0] and list(map(Fraction,out["expectation"]))==[1,Fraction(1,4)]
    # The page has two chains or none, with exact zero probability 7/8.
    lo,hi=map(Fraction,out["zero_bounds"]);assert lo<=Fraction(7,8)<=hi
    assert all(c in (0,2) for _,c in out["samples"])


def test_distinct_four_sets_in_square_and_three_vertex_refusal():
    words=("a","ba","ab","bab")
    t,q=study.structures(words,False)
    assert len(t)==4 and len(q)==1
    assert study.structures(words,True)==(t,q)
    r=study.page([["a","ba","bab"]],"WIDTH",123,False)
    assert r["zero_bounds"]==["1","1"]
