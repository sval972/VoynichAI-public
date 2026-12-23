"""Source-free frequency normalization, class invariants and opposing mechanism checks."""
from collections import Counter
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
from src.statistics import fitting_word_frequency as model
from src.statistics import shared_vocabulary_reuse as recent
from src.statistics import vocabulary_tilt as fresh_model
from tools.E2194_span import SignLaw


def rejects(function):
    try:
        function()
    except AssertionError:
        return
    raise AssertionError("Expected rejection")


def main():
    started = time.monotonic()
    rng = Random(2222001)
    maximum = 0.
    densities = partitions = draws = unfamiliar_equalities = 0
    for glyphs in (1,2,3):
        alphabet = tuple("abc"[:glyphs])+(" ",)
        prior = SignLaw([" ".join(rng.choices(alphabet[:-1],k=20))+" "],alphabet)
        rows = fresh_model.WordRows(prior)
        for width in (1,2,3,4):
            universe = ["".join(chars) for chars in product(alphabet[:-1],repeat=width)]
            for selected in (universe,universe[::2],[]):
                counts = {word:1+i%4 for i,word in enumerate(selected)}
                index = model.FrequencyIndex(counts,alphabet)
                original_counts = index.counts.copy()
                fresh = fresh_model.WordKernel(rows,index.compiled,width)
                kernel = model.FrequencyKernel(fresh,index)
                for offset in (-1.,0.,1.):
                    values = []
                    _,normalizer = fresh.adjusted(offset)
                    known_mass = exp(fresh.log_known-normalizer)
                    for word in universe:
                        vector = np.exp(kernel.component_logs(word,offset)[[0,2]])
                        expected = (known_mass*counts[word]/sum(counts.values())
                                    if word in counts else vector[0])
                        maximum = max(maximum,abs(vector[1]-expected))
                        assert abs(vector[1]-expected) < 1e-12
                        if word not in counts:
                            assert kernel.component_logs(word,offset)[0] == kernel.component_logs(word,offset)[2]
                            unfamiliar_equalities += 1
                        values.append(vector)
                        densities += 1
                    values = np.array(values)
                    assert np.max(abs(values.sum(axis=0)-1)) < 1e-12
                    mask = np.array([word not in counts for word in universe])
                    assert np.max(abs(values[mask].sum(axis=0)-fresh.adjusted(offset)[0])) < 1e-12
                    partitions += 1
                    before = rows.counts.copy()
                    for weights in ([1.,0.,0.],[0.,0.,1.],[.3,0.,.7]):
                        for _ in range(4):
                            result = kernel.draw(offset,weights,rng)
                            assert result["word"] in universe
                            draws += 1
                    assert index.counts == original_counts and np.array_equal(before,rows.counts)
    alphabet = tuple("ab ")
    for counts in ({"":1},{"a":0},{"a":-1},{"a":1.5},{"x":1},{"a b":1}):
        rejects(lambda:model.FrequencyIndex(counts,alphabet))
    probabilities = np.empty((4,4,3))
    probabilities[:] = [.99-1e-12,1e-12,.01]
    prior = SimpleNamespace(p=probabilities,start=3,alphabet=alphabet,
                            index={char:i for i,char in enumerate(alphabet)})
    rows = fresh_model.WordRows(prior)
    index = model.FrequencyIndex({"a":7},alphabet)
    kernel = model.FrequencyKernel(fresh_model.WordKernel(rows,index.compiled,1),index)
    sampled = kernel.draw(40.,[0.,0.,1.],Random(10))
    assert sampled["word"] == "b" and sampled["lexical_fallback"]
    assert sampled["positive_complement"] and sampled["base_attempts"] == 128

    # The actual estimators must distinguish the two opposing source inventories.
    alphabet = tuple("abc ")
    prior = SimpleNamespace(p=np.full((5,5,4),.25),start=4,alphabet=alphabet,
                            index={char:i for i,char in enumerate(alphabet)})
    stock = {"".join(chars) for chars in product(alphabet[:-1],repeat=3)}
    counts = {word:1 for word in stock}
    counts["aaa"] = 150
    index = model.FrequencyIndex(counts,alphabet)
    rows = fresh_model.WordRows(prior)
    fresh = fresh_model.WordKernel(rows,index.compiled,3)
    frequency = model.FrequencyKernel(fresh,index)
    memory = recent.Memory()
    for word in ("bbb","bbb","ccc"):
        memory.observe(word,True)
    local = recent.ReuseKernel(fresh,memory,recent.MutationIndex(stock,alphabet),
                               include_substitutions=False)
    mechanisms = {}
    for truth,teacher in (("FREQUENCY",frequency),("RECENT",local)):
        samples = [teacher.draw(.2,[.1,0.,.9],rng)["word"] for _ in range(800)]
        train = samples[:400]
        cases = [dict(weight=1.) for _ in train]
        learned_frequency = model.fit_frequency(cases,[frequency.component_logs(word,.2) for word in train])
        learned_recent = recent.fit_weights(cases,[local.component_logs(word,.2) for word in train],"WORD")
        scores = dict(FREQUENCY=fsum(frequency.log_probability(word,.2,learned_frequency["weights"])
                                     for word in samples[400:])/400/log(2),
                      RECENT=fsum(local.log_probability(word,.2,learned_recent["weights"])
                                  for word in samples[400:])/400/log(2))
        advantage = scores[truth]-scores["RECENT" if truth == "FREQUENCY" else "FREQUENCY"]
        assert advantage > .1
        mechanisms[truth] = dict(scores=scores,correct_advantage=advantage,
            frequency_weights=learned_frequency["weights"],recent_weights=learned_recent["weights"])
    proof = dict(status="PASS",seconds=time.monotonic()-started,maximum_delta=maximum,
        normalized_partitions=partitions,component_density_checks=densities,draws=draws,
        exact_unfamiliar_density_equalities=unfamiliar_equalities,shared_class_marginals=True,
        immutable_fitting_counts=True,pure_sampling=True,invalid_count_guards=6,
        rare_unknown_positive_complement_fallback=True,opposing_mechanisms=mechanisms,
        actual_payload_reads=0,protected_payload_reads=0)
    out = ROOT/"results/preparation/20261119_fitting_frequency"
    out.mkdir(parents=True,exist_ok=True)
    path = out/"math_qualification.json"
    assert not path.exists()
    path.write_text(json.dumps(proof,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
