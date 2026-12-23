from collections import Counter
from itertools import combinations
import pytest
from tools.three_stock_bounds import fit,units
from tools.check_three_stock import brute,replay,alternate


def test_tiny_oracle_all_bounds():
    universe = ["a","b","ab","ba","aa"]
    for words in combinations(universe,3):
        c = fit(Counter(words))
        assert replay(c)
        exact = next(k for k in range(1,4) if brute(words,k))
        assert c["lower"][0]<=exact<=c["upper"]
        for drop in (1,):
            assert all(brute(ws,c["upper"]) and not brute(ws,c["lower"][drop]-1)
                       for ws in combinations(words,len(words)-drop))


def test_empty_pieces_and_ambiguous_equal_cost():
    c=fit(Counter(["a"]))
    assert c["upper"]==1 and replay(c) and alternate(c)
    assert sum("" in s for s in c["stocks"])==2
    assert not brute(["a","b"],1)
    assert units("ockhchsh",True)=="oKCS"
    c["cuts"]=[["","","b"]]
    with pytest.raises(AssertionError):replay(c)


def test_obstruction_stronger_than_volume():
    c=fit(Counter("abcdefg"))
    assert 2**3>=7 and c["lower"][0]>=3 and replay(c)
    c["prices"][0]=[]
    with pytest.raises(AssertionError):replay(c)
