from copy import deepcopy
from itertools import permutations
from unittest import TestCase
from src.statistics.lexical_recombination_range import cell, routes


def test_certified_range_against_exhaustive_assignments():
    words=["axa","bxb","bxc","cxc"]
    known={"axa","bxc","cxb"}
    values=[sum(w[:2]+c in known for w,c in zip(words,perm)) for perm in permutations(w[-1] for w in words)]
    proof=cell(words,known)
    assert proof["minimum"]==[min(values)]*2 and proof["maximum"]==[max(values)]*2
    assert cell(words,known,proof)==proof


def test_reverse_route_coverage_and_ceiling():
    words=["abca","dbcd","axce"]
    assert routes(words)==routes(words,True)
    assert routes(words,False,1) is None and routes(words,True,1) is None


def test_wrong_primal_or_dual_rejected():
    words=["axb","cxd"]
    proof=cell(words,set(words))
    damaged=deepcopy(proof)
    damaged["large"]["assignment"][0][1]+=1
    with TestCase().assertRaises(AssertionError):cell(words,set(words),damaged)
    damaged=deepcopy(proof)
    damaged["small"]["bounds"][0]+=1
    with TestCase().assertRaises(AssertionError):cell(words,set(words),damaged)
