"""Qualify calibration, ROW updates and absent-reuse ambiguity on invented pages."""
from collections import Counter
from math import fsum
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

OUT = ROOT / "results/preparation/20261119_two_scale_math/calibration_qualification.json"


def main():
    start = time.monotonic()
    alphabet = (" ", "a", "b")
    law = SignLaw(["abba ba aaa", "baab bb bba"], alphabet)
    lengths = model.LengthLaw({3: 8, 4: 6, 5: 3})
    planted = dict(onset=.35, persistence=.7)
    cases = []
    symbols = 0
    scalar_counts = 0
    for group in range(6):
        rows, memory = model.PageRows(law), model.Memory()
        generated = [model.draw_record(60, rows, memory, lengths, planted, [0., 1., 0.], Random(7000+100*group+j))
                     for j in range(4)]
        original = model.PageRows(law)
        scalar = Counter()
        audit_memory = model.Memory()
        for text in generated:
            a = b = law.start
            scalar_q = []
            for char in text:
                c = law.index[char]
                if char != " ":
                    weights = {letter: 20*float(law.p[a, b, letter])+scalar[a, b, letter]
                               for letter in range(law.start) if alphabet[letter] != " "}
                    scalar_q.append(weights[c]/fsum(weights.values()))
                scalar[a, b, c] += 1
                a, b = b, c
            projected = model.record_cases(dict(text=text), original, audit_memory)
            assert np.max(np.abs(np.array(scalar_q)-np.array([q for case in projected for q in case["q"]]))) < 1e-14
            for case in projected:
                case["weight"] = 1000/(4*60)
                cases.append(case)
            symbols += len(text)
        assert int(original.counts.sum()) == sum(scalar.values()) == 240
        scalar_counts += sum(scalar.values())
    assert symbols == scalar_counts == 1440
    producer = model.fit_fragment(cases, alphabet, lambda: None)
    auditor = model.fit_fragment(cases, alphabet, lambda: None, True)
    assert abs(producer["onset"]-auditor["onset"]) < 1e-10
    assert abs(producer["persistence"]-auditor["persistence"]) < 1e-10
    components = []
    for case in cases:
        first, _ = model.word_components(case["word"], case["q"], case["pool"], case["counts"], alphabet, producer)
        second, _ = model.word_components(case["word"], case["q"], case["pool"], case["counts"], alphabet, auditor, True)
        assert np.array_equal(np.isfinite(first), np.isfinite(second))
        finite = np.isfinite(first)
        assert np.max(np.abs(first[finite]-second[finite])) < 1e-10
        components.append(first)
    fits = {name: model.fit_weights(cases, components, name) for name in model.MODELS}
    absent = [dict(weight=10.) for _ in range(3)]
    same = [np.array((-2., -2., -2.)) for _ in absent]
    ambiguous = model.fit_weights(absent, same, "TWO_SCALE")
    assert max(abs(value-1/3) for value in ambiguous["weights"]) < 1e-14
    result = dict(
        status="PASS", planted_parameters=planted, fitted_parameters=producer,
        auditor_parameters=auditor, mixture_fits=fits,
        all_word_components_and_scalar_ROW_paths_checked=len(cases),
        original_generated_symbols=symbols, deterministic_ROW_updates=scalar_counts,
        missing_reuse_components_remain_indistinguishable=ambiguous,
        source_payload_reads=0, protected_payload_reads=0,
        seconds=time.monotonic()-start,
    )
    with OUT.open("x", encoding="utf8") as stream:
        stream.write(json.dumps(result, indent=2)+"\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("mixture_fits", "fitted_parameters", "auditor_parameters", "missing_reuse_components_remain_indistinguishable")}))


if __name__ == "__main__":
    main()
