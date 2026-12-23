"""Fit and sample complete word-reuse laws with shared vocabulary probabilities."""
from collections import Counter
from math import fsum, isfinite
from random import Random

import numpy as np

from src.statistics import shared_vocabulary_reuse as model
from src.statistics import vocabulary_tilt as fresh_model
from tools import vocabulary_calibration as reference

MODELS = ("BASE", "EXACT", "SUBSTITUTION")


def projected(archive, split, folds, owned):
    assert archive["source_role"] == "DERIVED_E2218_ALL_TRAIN_FRAMES"
    assert archive["input_container_role"] == "DERIVED_E2217_ALL_TRAIN_FRAMES"
    assert archive["protected_access"] is False
    assert archive["raw_frames_preserved"] is True
    assert archive["N_layout_K_and_individual_widths_supplied"] is True
    assert archive["original_MS_first_words_omitted"] is True
    assert archive["base_model_parameter_changes"] == 0
    assert archive["fitting_vocabulary_additions"] == 0
    assert archive["original_table_body_reads"] == 0
    assert archive["original_generation_sidecar_body_reads"] == 0
    return reference.previous.schema.projected(archive, split, folds, owned)


def trace(records, prior, stock, compiled, index, offset, audit=False, budget=lambda: None):
    page = None
    output = []
    for record in records:
        if record["page"] != page:
            rows = fresh_model.AuditWordRows(prior) if audit else fresh_model.WordRows(prior)
            memory = model.Memory()
            page = record["page"]
        rows.reset_context()
        words = record["text"].split(" ")
        for position, word in enumerate(words):
            fresh = fresh_model.WordKernel(rows, compiled, len(word), audit)
            kernel = model.ReuseKernel(fresh, memory, index, audit)
            vector = kernel.component_logs(word, offset)
            output.append(dict(locus=record["locus"], position=position,
                               unknown=word not in stock,
                               unknown_probability=fresh.adjusted(offset)[0],
                               components=[float(value) if isfinite(value) else None
                                           for value in vector]))
            rows.observe_word(word)
            memory.observe(word, position+1 < len(words))
        budget()
    return output


def reserve_fit(records, prior, stock, compiled, index, offset, audit=False, budget=lambda: None):
    totals = Counter()
    for record in records:
        totals[record["group"]] += len(record["text"].split(" "))
    support = dict(words=sum(totals.values()), groups=len(totals))
    support["passes"] = support["words"] >= 200 and support["groups"] >= 6
    traced = trace(records, prior, stock, compiled, index, offset, audit, budget)
    groups = {record["locus"]: record["group"] for record in records}
    cases = [dict(weight=1000/totals[groups[row["locus"]]]) for row in traced]
    components = [np.array([-np.inf if value is None else value
                            for value in row["components"]]) for row in traced]
    fitted = model.fit_mixtures(cases, components)
    return dict(support=support, equal_group_word_denominators=dict(totals),
                records_sha256=reference.previous.base.digest(records),
                trace=traced, models=fitted)


def draw(records, prior, stock, compiled, index, offset, weights, seed,
         audit=False, budget=lambda: None):
    rng = Random(seed)
    page = None
    output = []
    channels = [0, 0, 0]
    fallbacks = attempts = complements = unknown = 0
    expected_unknown = []
    for record in records:
        if record["page"] != page:
            rows = fresh_model.AuditWordRows(prior) if audit else fresh_model.WordRows(prior)
            memory = model.Memory()
            page = record["page"]
        rows.reset_context()
        words = []
        widths = [len(word) for word in record["text"].split(" ")]
        for position, width in enumerate(widths):
            fresh = fresh_model.WordKernel(rows, compiled, width, audit)
            kernel = model.ReuseKernel(fresh, memory, index, audit,
                                       include_substitutions=weights[1] > 0)
            expected_unknown.append(fresh.adjusted(offset)[0])
            sampled = kernel.draw(offset, weights, rng)
            word = sampled["word"]
            assert len(word) == width
            rows.observe_word(word)
            memory.observe(word, position+1 < len(widths))
            words.append(word)
            channels[sampled["channel"]] += 1
            fallbacks += sampled["fallback"]
            attempts += sampled["base_attempts"]
            complements += sampled["positive_complement"]
            unknown += word not in stock
        output.append(" ".join(words))
        budget()
    return dict(texts=output, generated_unfamiliar=unknown,
                expected_unfamiliar=fsum(expected_unknown), channel_counts=channels,
                empty_channel_fallbacks=fallbacks, base_attempts=attempts,
                positive_complement_fallbacks=complements)
