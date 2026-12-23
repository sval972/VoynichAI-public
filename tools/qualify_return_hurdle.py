"""Finite, source-free qualification of the preselected return hurdle law."""
from itertools import product
from math import exp, fsum, log
from pathlib import Path
from random import Random
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import return_hurdle as study
from src.statistics.shared_vocabulary_reuse import ReuseKernel
from tools.qualify_reused_recall import trace_kernel
from src.statistics.factored_word_rows import FactoredPrior
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel


def main():
    started = time.monotonic()
    prior = FactoredPrior(["ab ba aaa bba "] * 4, tuple("ab "))
    maximum = 0.
    cases = samples = 0
    for width in range(1, 4):
        universe = ["".join(chars) for chars in product("ab", repeat=width)]
        for stock in (set(), {universe[0]}, set(universe[::2]), set(universe)):
            for past in ([], universe[:1], universe[::2], universe):
                models = []
                for audit in (False, True):
                    rows, memory, fit = trace_kernel(
                        prior, stock, [(word, True) for word in past], width, audit)
                    fresh = FactoredVocabularyKernel(rows, fit["compiled"], width, audit)
                    original = ReuseKernel(fresh, memory, fit["index"], audit)
                    models.append(study.HurdleKernel(original, .3, (-.8, .7), (.6, .2, .2), audit))
                for edited in (False, True):
                    densities = [[exp(model.log_probability(word, edited)) for word in universe]
                                 for model in models]
                    maximum = max(maximum, *(abs(fsum(values) - 1) for values in densities),
                                  max(abs(a-b) for a, b in zip(*densities, strict=True)))
                    base = [exp(models[0].kernel.fresh.log_probability(word, stock, .3))
                            for word in universe]
                    old = [exp(models[0].kernel.log_probability(word, .3, (.6, .2, .2)))
                           for word in universe]
                    for i, word in enumerate(universe):
                        unknown = int(word not in stock)
                        pool = models[0].parts(unknown)[0]
                        selected = [j for j, candidate in enumerate(universe)
                                    if int(candidate not in stock) == unknown]
                        returns = [j for j in selected if universe[j] in pool]
                        mass = fsum(base[j] for j in selected)
                        probability = fsum(base[j] for j in returns) / mass
                        offset = (-.8, .7)[unknown]
                        adjusted = probability * exp(offset) / (1-probability+probability*exp(offset))
                        seen = i in returns
                        target = returns if seen else [j for j in selected if j not in returns]
                        identity = old if edited else base
                        expected = mass * (adjusted if seen else 1-adjusted) * identity[i] / fsum(
                            identity[j] for j in target)
                        maximum = max(maximum, abs(expected - densities[0][i]))
                    rngs = [Random(61000 + cases), Random(61000 + cases)]
                    for _ in range(12):
                        words = [model.draw(rng, edited) for model, rng in zip(models, rngs, strict=True)]
                        assert words[0] == words[1]
                        samples += 1
                    cases += 1
                kernel = models[0].kernel
                zero = study.HurdleKernel(kernel, .3, (0., 0.), (.6, .2, .2))
                for word in universe:
                    maximum = max(maximum, abs(
                        zero.log_probability(word) - kernel.fresh.log_probability(word, stock, .3)))
    # Force exact positive-complement and finite-edit-edge dispatch.
    old_attempts = study.MAX_ATTEMPTS
    fallback_samples = 0
    try:
        study.MAX_ATTEMPTS = 0
        rows, memory, fit = trace_kernel(
            prior, {"aa"}, [("ab", True), ("bb", True), ("aa", True)], 2, False)
        kernel = ReuseKernel(FactoredVocabularyKernel(rows, fit["compiled"], 2), memory, fit["index"])
        model = study.HurdleKernel(kernel, .2, (.4, -.6), (.6, .2, .2))
        universe = ["".join(pair) for pair in product("ab", repeat=2)]
        rng = Random(61100)
        for edited in (False, True):
            expected = {word:exp(model.log_probability(word, edited)) for word in universe}
            counts = {word:0 for word in universe}
            for _ in range(6000):
                counts[model.draw(rng, edited)] += 1
            for word, probability in expected.items():
                tolerance = 6 * (probability * (1-probability) / 6000) ** .5 + .002
                assert abs(counts[word]/6000 - probability) < tolerance
            fallback_samples += 6000
    finally:
        study.MAX_ATTEMPTS = old_attempts
    teachers = []
    for probability, hits, sign in ((.2, 60, 1), (.8, 20, -1)):
        events = [dict(unknown=unknown, inside=log(probability), outside=log(1-probability),
                       seen=position<hits, weight=.01)
                  for unknown in (0, 1) for group in range(10) for position in range(100)]
        fitted = study.fit_event_offsets(events)
        assert all(row["status"] == "FINITE_OFFSET" and sign*row["offset"] > 0 for row in fitted.values())
        assert all(abs(row["gradient"]) < 1e-10 for row in fitted.values())
        teachers.append({key:row["offset"] for key,row in fitted.items()})
    forced = []
    for probability in (0., 1.):
        inside, outside = (0., -np.inf) if probability else (-np.inf, 0.)
        forced.append(study.event_logs(inside, outside, 20.))
    assert forced == [(-np.inf, 0.), (0., -np.inf)]
    assert maximum < 1e-9
    proof = dict(status="PASS", actual_native_admissions=0, actual_protected_admissions=0,
                 finite_cases=cases, paired_samples=samples, forced_exact_fallback_samples=fallback_samples,
                 maximum_delta=maximum, opposite_offset_teachers=teachers,
                 forced_events_preserved=True, zero_intercept_BASE_identity=True,
                 both_vocabulary_classes_normalized=True, seconds=time.monotonic()-started)
    destination = ROOT/"results/preparation/20261120_return_hurdle/math_qualification.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf8", newline="\n") as stream:
        json.dump(proof, stream, indent=2)
        stream.write("\n")
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
