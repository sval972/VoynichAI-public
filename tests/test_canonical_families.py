from collections import Counter
from itertools import combinations,product
import pytest

from src.statistics import canonical_families as cf


def images(w,alphabet):
    return {w}|{w[:i]+w[i+1:] for i in range(len(w))}|{
        w[:i]+c+w[i:] for i in range(len(w)+1) for c in alphabet}


def test_characterization_against_free_unseen_images():
    universe=["a","ab","aba","baba"]
    edges=list(zip(universe,universe[1:]))
    weights=[2,3,1]
    best=min(sum(w for (a,b),w in zip(edges,weights) if m[a]!=m[b])
             for vals in product(*(images(x,"ab") for x in universe)) for m in [dict(zip(universe,vals))])
    result=cf.case(Counter(dict(zip(edges,weights))))
    assert result["lower"]==result["upper"]==best==1
    assert result==cf.case(Counter(dict(zip(edges,weights))),True)


def test_extraction_ignores_copies_but_counts_occurrence_multiplicity():
    rows=[dict(group="g",text="a ab ab aba baba"),dict(group="g",text="baba")]
    assert cf.counts(rows)==cf.counts(rows,True)=={"g":[["a","ab",2],["ab","aba",2],["aba","baba",1]]}


def test_large_component_bounds_contain_exhaustive_optimum():
    words=["a"*i for i in range(1,15)]
    edges=list(zip(words,words[1:]))
    weights=[1,2,3,3,1,4,2,1,1,5,2,4,1]
    result=cf.case(Counter(dict(zip(edges,weights))))
    best,_=cf.exact(edges,weights,cf.path_triples(edges),True)
    assert 0<result["lower"]<=best<=result["upper"]
    assert result["components"][0]["certificate"]["method"]=="BOUNDS"


@pytest.mark.parametrize("weights,expected",[([1,1,1],"NINETY_PERCENT_EXCLUDED"),
                                              ([8,1,1],"NINETY_PERCENT_CONSTRUCTIBLE")])
def test_full_decision_and_threshold_equality(weights,expected):
    book={}
    for i in range(23):
        prefix=chr(97+i)
        words=[prefix+"x"*j for j in range(1,5)]
        book[prefix]=[[a,b,n*2] for (a,b),n in zip(zip(words,words[1:]),weights)]
    assert cf.evaluate(book)["status"]==cf.evaluate(book,True)["status"]==expected
    assert cf.evaluate({"one":book["a"]})["status"]=="INSUFFICIENT_SUPPORT"


def test_path_enumeration_degree_oracle_and_open_leave_one_group_case():
    # Attach a four-cycle and several leaves. Check every three-edge subset.
    es=[("a","ab"),("a","ba"),("b","ab"),("b","ba"),("ab","abc")]
    valid={tuple(indices) for indices in combinations(range(len(es)),3) if
           sorted(Counter(v for i in indices for v in es[i]).values())==[1,1,2,2]}
    assert set(cf.path_triples(es))==valid
    book={}
    for i in range(22):
        a=chr(97+i)
        seq=[a+"x"*n for n in range(1,5)]
        book[a]=[[x,y,w] for (x,y),w in zip(zip(seq,seq[1:]),[8,1,1])]
    book["z"]=[["z","zz",10],["zz","zzz",10],["zzz","zzzz",10]]
    assert cf.evaluate(book)["status"]=="OPEN_OR_MIXED"
