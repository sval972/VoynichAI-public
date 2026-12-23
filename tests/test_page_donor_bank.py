from random import Random
from fractions import Fraction
from src.statistics.page_donor_bank import calculate


def check(ds,ts):
    return calculate(ds,ts,lambda x,y:x==y,True,Random(4),127)


def test_swapped_whole_donors():
    ds=[list("abcd"),list("efgh")]
    r=check(ds,ds[::-1])
    assert (r["PRED"],r["BANK1"],r["BANKR"],r["POOL"])==(2,8,8,8)
    assert Fraction(r["expected"])==5 and r["possible_change"]==2


def test_mixed_word_pool_and_reused_line():
    ds=[list("abcdef"),list("ABCDEF")]
    r=check(ds,[list("abcABC"),list("defDEF")])
    assert r["BANK1"]==r["BANKR"]==8 and r["POOL"]==12
    r=check(ds,[ds[0],ds[0]])
    assert r["BANKR"]==12 and r["BANK1"]==7


def test_wildcard_is_per_line_not_per_word():
    ds=[list("abc"),list("defg")]
    r=check(ds,[list("xxxxx"),list("yyyy")])
    assert r["PRED"]==r["BANK1"]==r["BANKR"]==2 and r["POOL"]==0
    assert r["possible_change"]==0 and set(r["null"])=={2}
