from itertools import combinations
from random import Random
from src.statistics.divider_memory import certificate, evaluate, incompatible, trace_table


def test_maximum_against_brute_force_including_truncated_traces():
    rng = Random(2311)
    for _ in range(50):
        table = []
        for i in range(8):
            n = rng.randrange(1, 5)
            table.append((i, [rng.randrange(2) for _ in range(n)],
                          [rng.randrange(2) for _ in range(n)]))
        points = [(i, 0) for i in range(len(table))]
        brute = max(len(subset) for n in range(9) for subset in combinations(points, n)
                    if all(incompatible(table, a, b) for a, b in combinations(subset, 2)))
        assert len(certificate(table, points)) == brute


def test_reversed_decisions_and_distinct_states():
    splits = [["ab","cdefgh"], ["abc","defgh"], ["abcd","efgh"]]
    spans = {("g", str(i)): w for i, w in enumerate(splits)}
    for reverse in (False, True):
        result = evaluate(spans, reverse, True)["pooled"]
        assert result["states"] == 3 and result["errors"] >= 2
    assert trace_table({("g",): ["ab","cdef"]}, True)[0][2] == [0,0,0,1]


def test_empty_sites_and_no_external_cut():
    result = evaluate({("g",): ["a","b"]}, False, True)["pooled"]
    assert result["sites"] == result["states"] == result["cuts"] == 0
