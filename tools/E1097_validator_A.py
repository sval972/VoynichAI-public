"""Recursive exact full-tree comparison; strict primitive types."""
import math
def check(actual,expected):
    assert type(actual) is type(expected);t=type(expected)
    if t is dict:
        assert set(actual)==set(expected) and all(type(k) is str for k in actual)
        for k in expected:check(actual[k],expected[k])
    elif t is list:
        assert len(actual)==len(expected)
        for a,e in zip(actual,expected):check(a,e)
    else:
        assert t in [type(None),bool,int,float,str]
        if t is float:assert math.isfinite(actual) and math.isfinite(expected)
        assert actual==expected
    return True
