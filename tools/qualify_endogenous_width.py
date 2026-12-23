"""Owned exact normalization and mechanism sensitivity before native admission."""
from itertools import product
from math import exp, fsum, log
from pathlib import Path
from random import Random
from types import SimpleNamespace
import json
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import endogenous_width_words as model
from tools import crossed_stopping_extent as reference

OUT = ROOT/"results/preparation/20261119_endogenous_width_repair1"


def rows_fixture(seed):
    rng = np.random.default_rng(seed)
    p = rng.random((4, 4, 3))+.1
    p /= p.sum(axis=2, keepdims=True)
    law = SimpleNamespace(p=p, start=3, alphabet="ab ", index={"a":0, "b":1, " ":2})
    return model.WordRows(law)


def compositions(extent):
    for length in model.feasible(extent):
        if length == extent:
            yield [length]
        else:
            for tail in compositions(extent-length-1):
                yield [length]+tail


def enumerate_records(rows, extent):
    for widths in compositions(extent):
        for letters in product("ab", repeat=sum(widths)):
            offset, words = 0, []
            for length in widths:
                words.append("".join(letters[offset:offset+length]))
                offset += length
            yield words


def probability(rows, words, audit=False):
    remaining = sum(map(len, words))+len(words)-1
    total = 0.
    for word in words:
        width, _ = model.width_log_probability(rows, len(word), remaining, audit)
        total += width+rows.probability_pair(word)[1]
        remaining -= len(word)+(len(word) < remaining)
    assert remaining == 0
    return exp(total)


def main():
    start = time.monotonic()
    OUT.mkdir(parents=True, exist_ok=True)
    equations = 0
    for seed in range(3):
        for extent in range(1, 7):
            probabilities = []
            for words in enumerate_records(rows_fixture(seed), extent):
                p = probability(rows_fixture(seed), words)
                a = probability(rows_fixture(seed), words, True)
                assert abs(p-a) < 1e-12
                probabilities.append(p)
                equations += 1
            assert abs(fsum(probabilities)-1) < 1e-12
    comparisons = 0
    for seed in range(10):
        rows = rows_fixture(seed)
        for extent in (1, 2, 3, 8, 23, 71, 512):
            p = model.width_probabilities(rows, extent)
            a = model.width_probabilities(rows, extent, True)
            assert p[0] == a[0]
            assert max(abs(x-y) for x,y in zip(p[1],a[1],strict=True)) < 1e-12
            assert max(abs(x-y) for x,y in zip(p[2],a[2],strict=True)) < 1e-10
            assert abs(fsum(p[1])-1) < 1e-12
            comparisons += 1
        for extent in range(1, 16):
            p, a = rows_fixture(seed), rows_fixture(seed)
            rngp, rnga = Random(1000+extent), Random(1000+extent)
            remaining = extent
            while remaining:
                word = model.draw_word(p, remaining, rngp)
                other = model.draw_word(a, remaining, rnga, True)
                assert word == other and np.array_equal(p.counts,a.counts)
                remaining -= len(word)+(len(word) < remaining)
            assert rngp.getstate() == rnga.getstate()
    # Exact expected log score favors the generating width rule in either direction.
    rows = rows_fixture(101)
    allowed, intrinsic, _ = model.width_probabilities(rows, 8)
    rival = np.array([.5**length for length in allowed])
    rival /= rival.sum()
    left = fsum(p*log(p/q, 2) for p,q in zip(intrinsic,rival,strict=True))
    right = fsum(q*log(q/p, 2) for p,q in zip(intrinsic,rival,strict=True))
    assert left > .02 and right > .02
    equality = fsum(p*log(p/p,2) for p in intrinsic)
    missing = np.zeros(len(intrinsic)); missing[-1]=1.
    # Both full-support rivals miss an excluded deterministic all-final mechanism.
    assert abs(intrinsic[-1]-1) > .1 and abs(rival[-1]-1) > .1
    extreme = rows_fixture(7)
    extreme.p[:] = [.005, .005, .99]
    lp, _ = model.width_log_probability(extreme,512,512)
    la, _ = model.width_log_probability(extreme,512,512,True)
    assert np.isfinite(lp) and abs(lp-la) < 1e-9 and lp < -2000
    proof = dict(extreme_width512_log_probability=lp, status="PASS", seconds=time.monotonic()-start,
                 complete_record_normalizations=18, complete_record_probabilities=equations,
                 forward_backward_width_comparisons=comparisons, paired_draws=150,
                 opposed_expected_bit_gains=[left,right], equality=equality,
                 missing_family_final_probabilities=[intrinsic[-1],float(rival[-1])],
                 actual_or_protected_payload_reads=0)
    (OUT/"qualification.json").write_text(json.dumps(proof,indent=2)+"\n",encoding="utf-8")
    print(proof)


if __name__ == "__main__":
    try:
        main()
    except BaseException as error:
        import traceback
        OUT.mkdir(parents=True,exist_ok=True)
        (OUT/"original_failure.json").write_text(json.dumps(dict(type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc()),indent=2)+"\n",encoding="utf-8")
        raise
