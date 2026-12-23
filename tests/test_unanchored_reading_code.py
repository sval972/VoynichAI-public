from collections import Counter
from itertools import product
from src.statistics import unanchored_reading_code as study


def test_bit_distances_and_all_ties():
    vocab=["".join(w) for k in range(1,5) for w in product("ab",repeat=k)]
    for word in vocab:
        d=study.distance_fn(word)
        assert all(d(w)==study.edit_distance(word,w) for w in vocab+[""])
    table={"BA":Counter(foo=2),"AC":Counter(bar=3),"BBBB":Counter(foo=1000)}
    assert study.Translator(table,True).predict("AA")[1]=="bar"


def test_residual_equations_include_silent_sign_and_reject_overlapping_anchors():
    table={"A":Counter(x=2),"B":Counter(y=3),"ASB":Counter(xy=2),"X":Counter(xxx=3),"XX":Counter(xxx=2)}
    mono,prev=study.candidates(table,True)
    assert mono["S"][""]==prev["A","S"][""]==1
    assert study.Translator(table,True).predict("ASA")[2]=="xx"
    # Word X has a nonempty singleton anchor, and each terminal X in XX can also be silent.
    assert set(mono["X"])=={"","xxx"}


def test_missing_sign_and_majority_are_explicit():
    table={"A":Counter(a=3),"B":Counter(b=1,d=1)}
    t=study.Translator(table,True)
    assert t.predict("AB")[2:] == ("a?","a?")
    assert study.best(Counter(z=4,a=4))=="a"
