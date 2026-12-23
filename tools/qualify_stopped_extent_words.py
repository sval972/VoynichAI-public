"""Exact known-answer and resource qualification for stopped finite-N words."""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import exp, fsum, log, prod
from pathlib import Path
from random import Random
from types import SimpleNamespace
import json
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import stopped_extent_words as model
from src.statistics.two_scale_reuse import Memory
from tools.E2194_span import SignLaw

OUT = ROOT/"results/preparation/20261119_stopped_extent_math/complete_workload"


def toy_law(extreme=False):
    alphabet = ("a", "b", " ")
    p = np.empty((4, 4, 3))
    for a in range(4):
        for b in range(4):
            stop = .9999 if extreme else .8 if b == 0 else .2 if b == 1 else .5
            p[a, b] = ((1-stop)/2, (1-stop)/2, stop)
    return SimpleNamespace(alphabet=alphabet, index={c: i for i, c in enumerate(alphabet)}, start=3, p=p)


def raw_fraction(word, context):
    a, b = context
    result = Fraction(1)
    for char in word+" ":
        stop = Fraction(4, 5) if b == 0 else Fraction(1, 5) if b == 1 else Fraction(1, 2)
        c = {"a": 0, "b": 1, " ": 2}[char]
        result *= stop if c == 2 else (1-stop)/2
        a, b = b, c
    return result


def word_checks():
    checked = 0
    opposed = None
    for context in ((3, 3), (0, 2), (1, 2)):
        for length in range(1, 5):
            words = ["".join(letters) for letters in product("ab", repeat=length)]
            raw = [raw_fraction(word, context) for word in words]
            normalizer = sum(raw)
            stopped = [float(value/normalizer) for value in raw]
            for audit in (False, True):
                got = []
                for word, target in zip(words, stopped, strict=True):
                    rows = model.WordRows(toy_law(), audit)
                    rows.a, rows.b = context
                    erased, score = rows.probability_pair(word)
                    assert abs(exp(erased)-2.0**(-length)) < 1e-12
                    assert abs(exp(score)-target) < 1e-12
                    assert int(rows.counts.sum()) == length+1
                    got.append(exp(score))
                    checked += 1
                assert abs(fsum(got)-1) < 1e-12
            if context == (3, 3) and length == 2:
                gain = [log(p/.25)/log(2) for p in stopped]
                opposed = dict(under_stopped=fsum(p*g for p, g in zip(stopped, gain, strict=True)),
                               under_erased=fsum(gain)/4)
                assert opposed["under_stopped"] > .02 and opposed["under_erased"] < -.02
    for audit in (False, True):
        rows = model.WordRows(toy_law(True), audit)
        erased, stopped = rows.probability_pair("ab"*256)
        assert abs(stopped+512*log(2)) < 1e-8 and np.isfinite(stopped)
        assert abs(erased-stopped) < 1e-8
        checked += 1
    return checked, opposed


def compositions(extent):
    yield (extent,)
    for width in range(1, extent-1):
        for rest in compositions(extent-width-1):
            yield (width, *rest)


def extent_checks():
    counts = {1: 3, 2: 4, 3: 2}
    records = 3
    law = model.ExtentLaw(counts, records, 32)
    rho = Fraction(records+1, sum(counts.values())+2)
    def width(length):
        return (counts.get(length, 0)+Fraction(1, 2**length))/(sum(counts.values())+1)
    checks = 0
    opposed = None
    for extent in range(1, 10):
        paths = list(compositions(extent))
        masses = [rho*(1-rho)**(len(path)-1)*prod(width(length) for length in path) for path in paths]
        denominator = sum(masses)
        assert abs(float(denominator)-law.partition[extent]) < 1e-14
        stopped = [float(value/denominator) for value in masses]
        erased = []
        for path, target in zip(paths, stopped, strict=True):
            remaining = extent
            log_stopped = log_erased = 0.
            for length in path:
                log_stopped += law.log_probability(length, remaining, True)
                log_erased += law.log_probability(length, remaining, False)
                remaining -= length+(length < remaining)
            assert remaining == 0 and abs(exp(log_stopped)-target) < 1e-12
            erased.append(exp(log_erased))
            checks += 1
        assert abs(fsum(stopped)-1) < 1e-12 and abs(fsum(erased)-1) < 1e-12
        assert abs(law.expected_words(extent, True)-fsum(len(path)*p for path, p in zip(paths, stopped, strict=True))) < 1e-12
        assert abs(law.expected_words(extent, False)-fsum(len(path)*p for path, p in zip(paths, erased, strict=True))) < 1e-12
        if extent == 9:
            gains = [log(a/b)/log(2) for a, b in zip(stopped, erased, strict=True)]
            opposed = dict(under_stopped=fsum(p*g for p, g in zip(stopped, gains, strict=True)),
                           under_erased=fsum(p*g for p, g in zip(erased, gains, strict=True)),
                           expected_stopped=law.expected_words(extent, True),
                           expected_erased=law.expected_words(extent, False))
            assert opposed["under_stopped"] > .005*extent and opposed["under_erased"] < -.005*extent
    return checks, opposed


def record_log(text, stopped, copying):
    law = toy_law()
    rows = model.WordRows(law)
    memory = Memory()
    widths = model.ExtentLaw({1: 3, 2: 4, 3: 2}, 3, 8)
    remaining = len(text)
    values = []
    words = text.split(" ")
    for wi, word in enumerate(words):
        bank = memory.word_counts(len(word))
        erased, full = rows.probability_pair(word)
        base = full if stopped else erased
        probability = exp(base)
        if copying and bank:
            probability = .7*probability+.3*bank[word]/sum(bank.values())
        values.append(log(probability)+widths.log_probability(len(word), remaining, stopped))
        separator = wi+1 < len(words)
        memory.observe(word, separator)
        remaining -= len(word)+separator
    assert remaining == 0
    return fsum(values)


def record_checks():
    checks = 0
    for extent in range(1, 8):
        sums = [[], [], []]
        for letters in product("ab ", repeat=extent):
            text = "".join(letters)
            if text.startswith(" ") or text.endswith(" ") or "  " in text:
                continue
            for i, (stopped, copying) in enumerate(((False, False), (True, False), (True, True))):
                sums[i].append(exp(record_log(text, stopped, copying)))
        assert max(abs(fsum(values)-1) for values in sums) < 2e-11
        checks += len(sums)
    return checks


def resource_check():
    alphabet = tuple("abcdefghijklmnopqrstuvwxyz ")
    texts = ["abcdefghijklmnopqrstuvwxyz abcdefghijklmnopqrstuvwxyz",
             "zyxwvutsrqponmlkjihgfedcba abcdefghijklmnopqrstuvwxyz"]
    prior = SignLaw([text+" " for text in texts], alphabet)
    measurements = {}
    for audit in (False, True):
        timings = []
        for stopped in (False, True, True):
            rows = model.WordRows(prior, audit)
            memory = Memory()
            rng = Random(2212000)
            start = time.monotonic()
            for i in range(2000):
                if i % 7 == 0:
                    rows.reset_context()
                width = 3+i%6
                # COPY is costed as always taking its more expensive fresh branch.
                memory.word_counts(width)
                value = rows.draw_word(width, stopped, rng)
                memory.observe(value, i%7 != 6)
                assert len(value) == width
            timings.append(time.monotonic()-start)
        measurements["auditor" if audit else "producer"] = timings
    forecast = max(sum(values) for values in measurements.values())/2000*(5000+12676)*19
    return dict(measured_2000_words_per_model_seconds=measurements,
                exact_models=["ERASED", "STOPPED", "COPY_fresh_branch_upper_cost"],
                expected_full_generation_seconds=forecast, safety_factor=1.75,
                forecast_with_factor=1.75*forecast, admitted=1.75*forecast < 900)


def main():
    start = time.monotonic()
    words, word_truth = word_checks()
    extents, extent_truth = extent_checks()
    records = record_checks()
    resource = resource_check()
    result = dict(status="PASS", exact_word_cases=words, word_opposed_truth=word_truth,
                  exact_extent_paths=extents, extent_opposed_truth=extent_truth,
                  complete_record_normalizations=records, resource=resource,
                  actual_corpus_payload_reads=0, protected_payload_reads=0,
                  seconds=time.monotonic()-start)
    OUT.mkdir(parents=True, exist_ok=False)
    (OUT/"qualification.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
