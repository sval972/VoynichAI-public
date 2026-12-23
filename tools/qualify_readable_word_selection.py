"""Source-free Unicode kernels, complete partitions and offset-invariant fitting."""
from itertools import product
from math import exp, fsum, isfinite
from pathlib import Path
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import readable_word_selection as study
from src.statistics import vocabulary_tilt as original

OUT = ROOT/"results/preparation/20261120_readable_word_selection"


def main():
    started = time.monotonic()
    maximum, density_checks, partitions, invariant_cases = [0., ""], 0, 0, 0
    for size in (2, 5, 26, 164):
        letters = tuple(chr(0x100+i) for i in range(size))
        alphabet = (*letters, " ")
        a, b = letters[:2]
        texts = [a+b+a+" "+b+b+a+" "+a+" "]*5
        prior = study.factored.FactoredPrior(texts, alphabet)
        stock = {a, a+b, b+b, a+b+a}
        compiled = original.compile_stock(stock, alphabet)
        for audit in (False, True):
            rows = study.CounterWordRows(prior) if audit else study.factored.FactoredWordRows(prior)
            for context in range(3):
                for width in (1, 2, 3, 7):
                    fresh = study.FactoredVocabularyKernel(rows, compiled, width, audit)
                    dense = original.WordKernel(rows, compiled, width, audit)
                    maximum = study.reference.compare([value if isfinite(value) else None for value in (fresh.normalizer, fresh.log_known, fresh.log_unknown)],
                        [value if isfinite(value) else None for value in (dense.normalizer, dense.log_known, dense.log_unknown)], "kernel", maximum)
                    for word in (a*width, b*width):
                        for offset in (-3., 0., 3.):
                            left = fresh.log_probability(word, stock, offset)
                            right = dense.log_probability(word, stock, offset)
                            maximum = study.reference.compare(left, right, "density", maximum)
                            density_checks += 1
                rows.observe_word(a+b+a)
                if context == 1:
                    rows.reset_context()
    alphabet = tuple("ab ")
    prior = study.factored.FactoredPrior(["aba bb aa a b "]*5, alphabet)
    index = study.frequency.FrequencyIndex({"a":8, "aa":4, "ab":2, "aba":1}, alphabet)
    mutation = study.reuse.MutationIndex(index.stock, alphabet)
    rows = study.factored.FactoredWordRows(prior)
    memory = study.reuse.Memory()
    for word in ("ba", "bb", "aa", "aba", "a"):
        memory.observe(word, True)
    all_vectors = {}
    for offset in (-4., 0., 4.):
        vectors = []
        for width in range(1, 5):
            fresh = study.FactoredVocabularyKernel(rows, index.compiled, width)
            kernel = study.reuse.ReuseKernel(fresh, memory, mutation)
            frequency = study.frequency.FrequencyKernel(fresh, index)
            words = ["".join(chars) for chars in product("ab", repeat=width)]
            values = [np.array([*kernel.component_logs(word, offset),
                                frequency.component_logs(word, offset)[2]]) for word in words]
            for channel in range(4):
                total = fsum(exp(vector[channel]) for vector in values)
                maximum = study.reference.compare(total, 1., "partition", maximum)
                for flag in (False, True):
                    mass = fsum(exp(vector[channel]) for word, vector in zip(words, values, strict=True)
                               if (word not in index.stock) == flag)
                    expected = fresh.adjusted(offset)[0] if flag else 1-fresh.adjusted(offset)[0]
                    maximum = study.reference.compare(mass, expected, "class_partition", maximum)
                partitions += 1
            vectors.extend(values)
        all_vectors[offset] = vectors
    cases = [dict(weight=1+i%3) for i in range(len(all_vectors[0.]))]
    fits = {}
    for offset, vectors in all_vectors.items():
        fits[offset] = study.reuse.fit_mixtures(cases, [vector[:3] for vector in vectors])
        fits[offset]["FREQUENCY"] = study.frequency.fit_frequency(cases, [vector[[0, 1, 3]] for vector in vectors])
        for name in study.MODELS:
            maximum = study.reference.compare(fits[offset][name]["weights"], fits[0.][name]["weights"],
                                               "invariant_fit", maximum) if 0. in fits else maximum
    for offset in (-4., 4.):
        for vector, base in zip(all_vectors[offset], all_vectors[0.], strict=True):
            common = vector[0]-base[0]
            for channel in range(4):
                if isfinite(base[channel]):
                    maximum = study.reference.compare(vector[channel]-base[channel], common,
                                                       "common_class_factor", maximum)
                else:
                    assert vector[channel] == -np.inf
            for name in study.MODELS:
                maximum = study.reference.compare(fits[offset][name]["weights"], fits[0.][name]["weights"],
                                                   "invariant_weights", maximum)
            invariant_cases += 1
    records = [dict(order=0, words=[[word, word] for word in ("aba", "ba", "aa")]),
               dict(order=1, words=[[word, word] for word in ("bb", "aba", "ab")])]
    p = study.page_trace(records, 0, prior, index, mutation)
    a = study.page_trace(records, 0, prior, index,
                         study.reuse.MutationIndex(index.stock, alphabet, True), True)
    maximum = study.reference.compare(p, a, "page_trace", maximum)
    changed = [dict(records[0]), dict(records[1], words=[["aa", "aa"]]*3)]
    assert study.page_trace(changed, 0, prior, index, mutation)[:3] == p[:3]
    assert study.page_trace(records[:1], 0, prior, index, mutation) == p[:3]
    boundary = study.reuse.Memory()
    boundary.observe("a"*510, True)
    boundary.observe("bb", False)
    assert boundary.word_counts(510) == {} and boundary.word_counts(2) == {"bb":1}
    long = study.FactoredVocabularyKernel(study.factored.FactoredWordRows(prior), index.compiled, 512)
    assert isfinite(long.log_probability("a"*512, index.stock, 10000.))
    proof = dict(status="PASS", seconds=time.monotonic()-started,
        density_checks=density_checks, complete_channel_partitions=partitions,
        offset_invariant_word_cases=invariant_cases, offset_invariant_mixture_fits=True,
        alphabet_sizes=[2, 5, 26, 164], dense_factored_and_counter_identity=True,
        source_run_context_page_memory_and_future_controls=True, cache512_boundary=True,
        extreme_width512=True, maximum_delta=maximum, actual_payload_reads=0, protected_payload_reads=0)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT/"math_qualification.json"
    assert not path.exists()
    path.write_text(json.dumps(proof, indent=2)+"\n", encoding="utf-8")
    print(proof)


if __name__ == "__main__":
    main()
