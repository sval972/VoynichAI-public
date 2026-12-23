from itertools import permutations,product
from fractions import Fraction
import numpy as np
from src.statistics import leaf_word_partners as s


def test_degree_projection_and_cell_expectation_on_every_map():
    words=list("abcdef")
    a=s.face_graph(["abc","ad","df","de","ab"],words)
    b=s.face_graph(["de","bef","ab","cde"],words,True)
    cells=[[0,1,2],[3,4],[5]]
    orders=np.array([sum((list(g) for g in p),[]) for p in product(*(permutations(g) for g in cells))])
    raw,adj=s.count_scores(a,b,orders,False)
    raw2,adj2=s.count_scores(a,b,orders,True)
    assert np.array_equal(raw,raw2) and np.array_equal(adj,adj2)
    assert s.mean_scores(a,b,cells)==(Fraction(int(raw.sum()),len(raw)),Fraction(int(adj.sum()),len(adj)))
    assert not s.doubled_centered(a).sum(axis=0).any()


def test_direction_support_and_immutable_repeats():
    words=["w"+c+"z" for c in "abcdefgh"]
    front=[[words[i],words[(i+1)%8]] for i in range(8)]
    disjoint=[[words[i],words[(i+3)%8]] for i in range(8)]
    for back,direction in ((front,"PARTNER_EXCESS"),(disjoint,"PARTNER_DEFICIT")):
        rows={str(i):s.leaf(front,back,str(i),draws=199) for i in range(12)}
        assert rows["0"]==s.leaf(front,back,"0",True,draws=199)
        assert s.evaluate(rows,"ENDS")["status"]==direction
    assert s.evaluate({"one":s.leaf([["x","x"]],[["x"]],"one")},"ENDS")["status"]=="INSUFFICIENT_SUPPORT"
