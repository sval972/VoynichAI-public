from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import prod

import pytest

from src.statistics import currier_balanced_words as study


def test_two_equal_mass_allocations_under_arbitrary_margins():
    words = ("abc", "def", "aec", "dbf")
    target = tuple(sorted((a,b)) for a,b in zip(*words[:2]))
    assignments = [p for p in combinations(words,2) if tuple(sorted(x) for x in zip(*p)) == target]
    assert assignments == [words[:2],words[2:]]
    base = dict(zip(words,[2,7,11,19]))
    def weight(word,style):
        return base[word]*prod(Fraction(3+ord(c)*(j+1), 13+j if style=="A" else 7+ord(c)+2*j)
                               for j,c in enumerate(word))
    masses = [prod(weight(w,"A" if w in p else "B") for w in words) for p in assignments]
    assert masses[0] == masses[1]


def test_digram_prediction_removes_all_four_whole_words():
    cell = ("",3,False)
    p,q = ("aac","bbc"),("abc","bac")
    cells = {
        ("g1","A"):{cell:Counter(aac=100,bbc=57,aad=10,bbd=9)},
        ("g2","B"):{cell:Counter(abc=17,bac=21,abd=6,bad=9)},
        ("held","B"):{cell:Counter(aad=99999)}}
    folds = {"g1":0,"g2":1,"held":2}
    fit = study.trained(cells,folds,{2})
    actual = study.probabilities(fit,cell,p,q,26,True)
    reduced = {g:{cell:Counter({w:n for w,n in cs[cell].items() if w not in p+q})}
               for g,cs in cells.items()}
    clean = study.probabilities(study.trained(reduced,folds,{2}),cell,p,q,26,False)
    assert actual[0] == clean[0] and clean[1] == .5
    assert all(x > .5 for x in actual)
    assert study.probabilities(fit,cell,q,p,26,False) == pytest.approx([1-x for x in actual])


def test_inventory_admits_each_occurrence_once():
    c = ("H",3,0,True)
    data = {("f1","A"):{(c,("","bc")):Counter(a=3,d=2),
                        (("H",3,1,True),("a","c")):Counter(b=3)}}
    assert study.inventories(data)[("f1","A")]["H",3,True] == {"abc":3,"dbc":2}


def test_agree_on_pair_signatures_and_multiplicity():
    cell = ("",3,False)
    words = {cell:Counter({"abc":7,"aec":5,"dbf":11,"def":13})}
    result = study.pair_table(words,False)
    assert result == study.pair_table(words,True)
    assert result[cell,("ad","be","cf")] == {("abc","def"):91,("aec","dbf"):55}
    assert study.evaluate([],0)["status"] == "INSUFFICIENT_SUPPORT"
