from collections import Counter
from itertools import combinations,permutations,product
from math import exp,fsum,log
from random import Random

import pytest

from src.models import branching_relatives as words
from src.models import ordered_parent_tree as tree


def enumerate_trees(n):
    for assignment in product(*(range(j) for j in range(1,n))):
        arcs=list(zip(assignment,range(1,n)))
        if not any(a<c<b<d or c<a<d<b for (a,b),(c,d) in combinations(arcs,2)):
            yield (-1,*assignment)


@pytest.mark.parametrize("n",range(1,8))
def test_exact_edge_and_tree_sums(n):
    parents=list(enumerate_trees(n))
    assert len(parents)==tree.shapes(n)
    marginal=tree.edge_counts(n)
    for j,row in enumerate(marginal):
        assert list(row)==[sum(p[j]==i for p in parents) for i in range(j)]
    rows=[[(i*i-2*j+i*j)/7 for i in range(j)] for j in range(n)]
    expected=log(fsum(exp(fsum(rows[j][p[j]] for j in range(1,n))) for p in parents)/len(parents))
    direct=fsum(log(fsum(exp(rows[j][i])*marginal[j][i] for i in range(j))/len(parents)) for j in range(1,n))
    for audit in (False,True):assert tree.log_factors(rows,audit)==pytest.approx((expected,direct))


def test_topology_sampling_and_identical_edge_margins():
    rng=Random(719)
    legal=set(enumerate_trees(5))
    for coherent in (False,True):
        draws=[tree.sample_parents(5,coherent,rng) for _ in range(5000)]
        assert all(p in legal for p in draws)==coherent
        for j in range(1,5):
            for i,w in enumerate(tree.edge_counts(5)[j]):
                assert sum(p[j]==i for p in draws)/len(draws)==pytest.approx(w/len(legal),abs=.027)


def relation(a,b):
    return "exact" if a==b else "added" if a[0]==b[0] else "other"


def test_complete_page_normalization_and_identifiable_information():
    # All 96 labeled assignments have precisely the same page inventory and margins.
    probs=[]
    theta=log(5)
    for starts,ends,middle in product(permutations(["aa","ba"]),permutations(["ab","bb"]),
                                     permutations(["ac","bc","ad","bd"])):
        lines=[[starts[i],*middle[2*i:2*i+2],ends[i]] for i in range(2)]
        ledger,hist=words.observe(lines,relation)
        scores=[words.score(r,theta) for r in ledger]
        assert all(words.score(r,theta,True)==pytest.approx(s) for r,s in zip(ledger,scores))
        probs.append([exp(fsum(s[law] for s in scores)) for law in words.LAWS])
    for column in zip(*probs):assert fsum(column)==pytest.approx(1.)
    for a,b in ((1,2),(2,1),(1,0),(2,0)):
        assert fsum(p[a]*log(p[a]/p[b]) for p in probs)>1e-6
    assert all(p[0]==pytest.approx(1/96) for p in probs)
    assert any(p[1]>p[2] for p in probs) and any(p[1]<p[2] for p in probs)


def test_depletion_tilt_and_signed_pair_counts():
    lines=[["aa","ab","ba","bb"],["ba","bc","ac","bd"],["ax"]]
    ledger,hist=words.observe(lines,relation)
    theta=words.strength(hist)
    assert abs(words.derivative(hist,theta))<1e-12
    assert all(max(words.score(r,0).values())-min(words.score(r,0).values())<1e-12 for r in ledger)
    for law in words.LAWS:
        new=words.generate(lines,relation,theta,law,19022)
        assert words.stocks(new)==words.stocks(lines)
    for text in permutations(["ax","bx","ay","by"]):
        m=words.moments(text,relation)
        assert m==words.moments(text,relation,True)
        assert m[-1]==int(text[0][0]==text[2][0] and text[1][0]==text[3][0])-int(text[0][0]==text[3][0] and text[1][0]==text[2][0])
    assert words.strength(Counter({(1,10,0):1000}))==pytest.approx(-log(16))
    assert words.strength(Counter({(1,10,1):1000}))==pytest.approx(log(16))


def test_fixed_added_relation_matches_independent_parser():
    units=list("abcdefghijklmnopqrstuvwxyz")+["ch","sh","ckh"]
    terms=["che","she","ee","ckhe","e","eche","ece","chee","ch"]
    indexing=words.relation(units)
    split=words.relation(units,True)
    for a,b in product(terms,repeat=2):assert indexing(a,b)==split(a,b)
    assert indexing("che","she")=="typed"
    assert indexing("e","ckhe")=="added"
