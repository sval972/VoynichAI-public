"""Source-free probability, causal-memory and mechanism discrimination checks."""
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
from src.statistics import shared_vocabulary_reuse as model
from src.statistics import vocabulary_tilt as fresh_model
from tools.E2194_span import SignLaw


def main():
    started = time.monotonic()
    rng = Random(2221001)
    maximum = 0.
    partitions = densities = draws = 0
    for glyphs in (1, 2, 3):
        alphabet = tuple("abc"[:glyphs]) + (" ",)
        prior = SignLaw(["a a a "] + [" ".join(rng.choices(alphabet[:-1], k=8))+" "],
                        alphabet)
        rows = fresh_model.WordRows(prior)
        auditor = fresh_model.AuditWordRows(prior)
        for width in (1, 2, 3):
            universe = ["".join(chars) for chars in product(alphabet[:-1], repeat=width)]
            memory = model.Memory()
            for word in universe[:4]:
                memory.observe(word, True)
            for stock in (set(), set(universe), set(universe[::2])):
                compiled = fresh_model.compile_stock(stock, alphabet)
                left = model.ReuseKernel(fresh_model.WordKernel(rows, compiled, width),
                                         memory, model.MutationIndex(stock, alphabet))
                right = model.ReuseKernel(fresh_model.WordKernel(auditor, compiled, width, True),
                                          memory, model.MutationIndex(stock, alphabet, True), True)
                # Enumerate every donor, position and changed sign independently.
                changed = [{}, {}]
                for donor, count in memory.word_counts(width).items():
                    for position, old in enumerate(donor):
                        first, second = rows.a, rows.b
                        for char in donor[:position]:
                            first, second = second, rows.law.index[char]
                        weights = rows.distribution(first, second, width-position,
                                                    left.fresh.harmonics).copy()
                        weights[rows.law.index[old]] = 0.
                        if not weights.sum():
                            continue
                        weights /= weights.sum()
                        for code, char in enumerate(alphabet[:-1]):
                            if char == old:
                                continue
                            word = donor[:position]+char+donor[position+1:]
                            bank = changed[int(word not in stock)]
                            bank[word] = bank.get(word, 0.) + count*weights[code]
                for offset in (-1., 0., 1.):
                    probabilities = []
                    for word in universe:
                        vector = np.exp(left.component_logs(word, offset))
                        checked = np.exp(right.component_logs(word, offset))
                        unknown = int(word not in stock)
                        class_mass = left.fresh.adjusted(offset)[0]
                        if not unknown:
                            class_mass = 1-class_mass
                        bank = changed[unknown]
                        expected_edit = (class_mass*bank.get(word, 0.)/fsum(bank.values())
                                         if bank else vector[0])
                        maximum = max(maximum, float(np.max(abs(vector-checked))),
                                      abs(vector[1]-expected_edit))
                        assert abs(vector[1]-expected_edit) < 1e-12
                        assert np.max(abs(vector-checked)) < 1e-12
                        probabilities.append(vector)
                        densities += 1
                    probabilities = np.array(probabilities)
                    assert np.max(abs(probabilities.sum(axis=0)-1)) < 1e-12
                    mask = np.array([word not in stock for word in universe])
                    expected_mass = left.fresh.adjusted(offset)[0]
                    assert np.max(abs(probabilities[mask].sum(axis=0)-expected_mass)) < 1e-12
                    partitions += 1
                    before = rows.counts.copy()
                    memory_before = list(memory.words)
                    for weights in ([1., 0., 0.], [0., 1., 0.], [0., 0., 1.]):
                        for _ in range(4):
                            result = left.draw(offset, weights, rng)
                            assert result["word"] in universe
                            draws += 1
                    optimized = model.ReuseKernel(left.fresh, memory, left.index,
                                                  include_substitutions=False)
                    for weights in ([1., 0., 0.], [.2, 0., .8]):
                        assert left.draw(offset, weights, Random(19)) == optimized.draw(
                            offset, weights, Random(19))
                    assert np.array_equal(before, rows.counts)
                    assert list(memory.words) == memory_before
        rows.observe_word("a")
        auditor.observe_word("a")
        assert np.array_equal(rows.counts, auditor.counts)
    # Exact512-address boundary, real separators and virtual-EOS exclusion.
    memory = model.Memory()
    memory.observe("a"*256, True)
    memory.observe("b"*255, False)
    assert memory.total == 512 and memory.word_counts(256)["a"*256] == 1
    memory.observe("a", False)
    assert not memory.word_counts(256) and memory.word_counts(255)["b"*255] == 1

    # Rare alternate signs remain sampleable at the longest supported width.
    alphabet = tuple("ab ")
    probabilities = np.empty((4, 4, 3))
    probabilities[:] = [.99-1e-12, 1e-12, .01]
    prior = SimpleNamespace(p=probabilities, start=3, alphabet=alphabet,
                            index={char:i for i,char in enumerate(alphabet)})
    rows = fresh_model.WordRows(prior)
    stock = {"a"*512}
    memory = model.Memory()
    memory.observe("a"*512, False)
    rare = model.ReuseKernel(fresh_model.WordKernel(
        rows, fresh_model.compile_stock(stock, alphabet), 512),
        memory, model.MutationIndex(stock, alphabet))
    assert abs(rare.edit_totals[1]-512) < 1e-12 and rare.edit_totals[0] == 0
    for _ in range(8):
        sampled = rare.draw(40., [0., 1., 0.], rng)["word"]
        assert len(sampled) == 512 and sampled.count("b") == 1
        assert np.isfinite(rare.component_logs(sampled, 40.)[1])

    # Opposing known channels use the actual fitting and scoring entry points.
    alphabet = tuple("abc ")
    prior = SimpleNamespace(p=np.full((5, 5, 4), .25), start=4,
                            alphabet=alphabet, index={char:i for i,char in enumerate(alphabet)})
    stock = {"".join(chars) for chars in product(alphabet[:-1], repeat=3)}
    rows = fresh_model.WordRows(prior)
    memory = model.Memory()
    for word in ("aaa", "aaa", "bbb", "abc"):
        memory.observe(word, True)
    kernel = model.ReuseKernel(fresh_model.WordKernel(
        rows, fresh_model.compile_stock(stock, alphabet), 3),
        memory, model.MutationIndex(stock, alphabet))
    distinctions = {}
    for name, truth in (("EXACT", [.1, 0., .9]), ("SUBSTITUTION", [.1, .85, .05])):
        samples = [kernel.draw(.2, truth, rng)["word"] for _ in range(800)]
        training = [kernel.component_logs(word, .2) for word in samples[:400]]
        fits = model.fit_mixtures([dict(weight=1.) for _ in training], training)
        held = [kernel.component_logs(word, .2) for word in samples[400:]]
        scores = {label: fsum(model.log_mixture(vector, fitted["weights"])
                              for vector in held)/len(held)/log(2)
                  for label, fitted in fits.items()}
        if name == "EXACT":
            assert scores["EXACT"]-scores["BASE"] > .1
            assert scores["SUBSTITUTION"]-scores["EXACT"] < .05
        else:
            assert scores["SUBSTITUTION"]-scores["EXACT"] > .1
        distinctions[name] = dict(scores=scores, weights={
            label: fitted["weights"] for label, fitted in fits.items()})
    proof = dict(status="PASS", seconds=time.monotonic()-started,
                 maximum_delta=maximum, normalized_partitions=partitions,
                 component_density_checks=densities, draws=draws,
                 shared_class_marginals=True, pure_draws=True,
                 zero_weight_channel_optimization_exact=True, rare_width512=True,
                 exact_address_boundary=True, opposing_mechanisms=distinctions,
                 actual_payload_reads=0, protected_payload_reads=0)
    target = ROOT/"results/preparation/20261119_shared_vocabulary_reuse"
    target.mkdir(parents=True, exist_ok=True)
    destination = target/"math_qualification.json"
    assert not destination.exists()
    destination.write_text(json.dumps(proof, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
