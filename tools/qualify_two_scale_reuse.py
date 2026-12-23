"""Source-free normalization and opposed-scale qualification."""
from collections import Counter, defaultdict
from fractions import Fraction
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
from src.statistics import two_scale_reuse as model
from tools.E2194_span import SignLaw

OUT = ROOT / "results/preparation/20261119_two_scale_math"
ALPHABET = (" ", "a", "b")
PARAMETERS = dict(onset=.7, persistence=.8)


def direct_span(word, pool, onset, persistence):
    """Enumerate all hidden operations with exact probabilities and moments."""
    states = {(None, (0, 0, 0, 0)): Fraction(1)}
    for char in word:
        following = defaultdict(Fraction)
        for (address, counts), mass in states.items():
            if address is None:
                options = [(None, (1-onset)/2, (0, 1, 0, 0))]
                options += [(j, onset/len(pool), (1, 1, 0, 0))
                            for j, (letter, _) in enumerate(pool) if letter == char]
            else:
                options = [(address, Fraction(1), (0, 0, 0, 0))] if pool[address][0] == char else []
            for at, probability, added in options:
                updated = tuple(a+b for a, b in zip(counts, added, strict=True))
                if at is None or not pool[at][1]:
                    following[None, updated] += mass * probability
                else:
                    stopped = tuple(a+b for a, b in zip(updated, (0, 0, 0, 1), strict=True))
                    continued = tuple(a+b for a, b in zip(updated, (0, 0, 1, 1), strict=True))
                    following[None, stopped] += mass * probability * (1-persistence)
                    following[at+1, continued] += mass * probability * persistence
        states = following
    total = sum(states.values())
    expected = [sum(mass * counts[k] for (_, counts), mass in states.items()) / total for k in range(4)]
    return float(total), np.array([float(value) for value in expected])


def normalization():
    law = SignLaw(["abba ba", "baab aa"], ALPHABET)
    lengths = model.LengthLaw({1: 3, 2: 7, 4: 2})
    checks = 0
    for remaining in range(1, 10):
        allowed, _ = lengths.options(remaining)
        assert abs(fsum(exp(lengths.log_probability(length, remaining)) for length in allowed)-1) < 1e-12
        checks += 1
    # Very long unseen widths retain a finite log probability.
    assert np.isfinite(lengths.log_probability(2000, 2000))
    weights = ([1., 0., 0.], [.3, .7, 0.], [.3, 0., .7], [.2, .4, .4])
    for extent in range(1, 8):
        totals = [0.] * len(weights)
        for symbols in product(ALPHABET, repeat=extent):
            text = "".join(symbols)
            if text.startswith(" ") or text.endswith(" ") or "  " in text:
                continue
            for index, mixture in enumerate(weights):
                rows = model.PageRows(law, audit=index % 2 == 1)
                memory = model.Memory()
                for word, separator in (("abba", True), ("ba", False)):
                    rows.word_path(word)
                    if separator:
                        rows.observe(" ")
                    memory.observe(word, separator)
                bits = model.score_record(dict(text=text), rows, memory, lengths, PARAMETERS, mixture, audit=index % 2 == 1)
                totals[index] += exp(fsum(bits))
        assert max(abs(value-1) for value in totals) < 2e-11, (extent, totals)
        checks += len(totals)
    return checks


def span_checks():
    checked = 0
    for source_words in (("a",), ("ab",), ("aba", "bb")):
        memory = model.Memory()
        for word in source_words:
            memory.observe(word, True)
        pool = memory.pool()
        for width in range(1, 5):
            for letters in product("ab", repeat=width):
                word = "".join(letters)
                expected, moments = direct_span(word, pool, Fraction(7, 10), Fraction(4, 5))
                for audit in (False, True):
                    values, got = model.word_components(
                        word, [.5]*width, pool, Counter(), ALPHABET, PARAMETERS, audit, True,
                    )
                    assert abs(exp(values[1])-expected) < 1e-12
                    assert np.max(np.abs(got-moments)) < 1e-10
                    checked += 1
    return checked


def opposed_scales():
    contexts = (("aaa", "bbb"), ("abba", "baab"))
    truth_weights = [.1, .45, .45]
    cases, vectors, truths = [], [], []
    for context in contexts:
        memory = model.Memory()
        for word in context:
            memory.observe(word, True)
        probabilities = []
        for letters in product("ab", repeat=4):
            word = "".join(letters)
            values, _ = model.word_components(word, [.5]*4, memory.pool(), memory.word_counts(4), ALPHABET, PARAMETERS)
            probability = exp(model.log_mixture(values, truth_weights))
            cases.append(dict(weight=50000*probability))
            vectors.append(values)
            truths.append(probability/2)
            probabilities.append(probability)
        assert abs(fsum(probabilities)-1) < 1e-12
    fitted = {name: model.fit_weights(cases, vectors, name) for name in model.MODELS}
    scores = {name: fsum(p*model.log_mixture(v, result["weights"]) for p, v in zip(truths, vectors, strict=True))/model.LN2
              for name, result in fitted.items()}
    gains = {name: scores["TWO_SCALE"]-scores[name] for name in ("ROW", "FRAGMENT", "WORD")}
    assert all(value > .02 for value in gains.values()), gains
    # The absent whole-word bank still leaves a productive fragment advantage.
    first = model.Memory()
    for word in contexts[0]:
        first.observe(word, True)
    values, _ = model.word_components("aaaa", [.5]*4, first.pool(), first.word_counts(4), ALPHABET, PARAMETERS)
    assert values[1] > values[0] and values[2] == values[0]
    second = model.Memory()
    for word in contexts[1]:
        second.observe(word, True)
    values, _ = model.word_components("abba", [.5]*4, second.pool(), second.word_counts(4), ALPHABET, PARAMETERS)
    assert values[2] > values[1] and values[2] > values[0]
    return dict(gains_bits_per_word=gains, fitted=fitted, missing_whole_width_and_exact_word_opposed=True)


def memory_and_generation():
    memory = model.Memory()
    memory.observe("a"*511, True)
    assert memory.word_counts(511)["a"*511] == 1
    memory.observe("bb", False)
    assert len(memory.addresses) == 512 and not memory.word_counts(511)
    assert sum(letter == "a" for letter, _ in memory.pool()) == 509
    assert memory.word_counts(2)["bb"] == 1
    assert memory.pool()[508][1] is False
    law = SignLaw(["abba ba", "baab aa"], ALPHABET)
    lengths = model.LengthLaw({1: 3, 2: 7, 4: 2})
    checks = 0
    for mixture in ([1., 0., 0.], [.3, .7, 0.], [.3, 0., .7], [.2, .4, .4]):
        for extent in (1, 2, 3, 10, 100):
            rows, memory = model.PageRows(law), model.Memory()
            for repetition in range(3):
                text = model.draw_record(extent, rows, memory, lengths, PARAMETERS, mixture, Random(1000+checks))
                assert len(text) == extent and set(text) <= set(ALPHABET)
                checks += 1
    return checks


def main():
    start = time.monotonic()
    result = dict(
        status="PASS", finite_record_and_width_normalizations=normalization(),
        exact_hidden_path_and_moment_checks=span_checks(),
        scale_discrimination=opposed_scales(),
        generation_and_memory_checks=memory_and_generation(),
        source_payload_reads=0, protected_payload_reads=0,
        seconds=time.monotonic()-start,
    )
    OUT.mkdir(parents=True, exist_ok=False)
    (OUT / "qualification.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")
    print(json.dumps({key: value for key, value in result.items() if key != "scale_discrimination"}))


if __name__ == "__main__":
    main()
