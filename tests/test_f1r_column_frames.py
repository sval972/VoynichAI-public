from collections import Counter
from random import Random

from tools.f1r_calibrate import keybook, top
from tools.f1r_calibration_audit import read_window
from tools.f1r_column_admission import COLUMNS, SIGNS, encode, triple


def test_ambiguous_units_and_digraphs():
    assert triple("ainoda") == ("o","d","a")
    assert triple("inoda") == ("I","o","d")
    assert triple("aiinor") is None
    assert triple("ckhodarp") == ("o","d","a")
    assert triple("dad") == ("d","a","d")


def test_independent_first_window():
    rng=Random(2366)
    for _ in range(2000):
        s="".join(rng.choice("adpfostricnhz") for _ in range(rng.randint(2,14)))
        got=triple(s)
        expected=(got[0]+got[2],got[1]) if got else None
        assert read_window(s)==expected


def test_comparator_tie_falls_back_to_reference():
    assert top({},Counter(o=5))=="o"
    assert top(Counter(d=2,a=2),Counter(d=2,a=3))=="a"
    assert top(Counter(d=2,a=2),Counter(d=3,a=3))=="d"
    for side,letters in COLUMNS.items():
        assert len(set(letters))==len(SIGNS)
        assert sum(a==b for a,b in zip(letters,keybook()[side+"_near"]))==4
        assert encode(letters,letters)=="darofspbtinnc"
