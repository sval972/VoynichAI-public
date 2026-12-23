"""Off-group frequency fitting, complete forecasts and shape-only generation."""
from collections import Counter
from math import fsum, isfinite
from random import Random

import numpy as np

from src.statistics import fitting_word_frequency as model
from src.statistics import vocabulary_tilt as fresh_model
from tools import E2221 as reference


def fitting_index(records, held, alphabet, audit=False):
    excluded = (held, (held+1)%5)
    if audit:
        counts = Counter(word for row in records for word in row["text"].split(" "))
        counts.subtract(word for row in records if row["fold"] in excluded
                        for word in row["text"].split(" "))
        assert all(value >= 0 for value in counts.values())
        counts = +counts
    else:
        counts = Counter(word for row in records if row["fold"] not in excluded
                         for word in row["text"].split(" "))
    return model.FrequencyIndex(counts, alphabet)


def projected(archive, split, folds, owned):
    assert archive["source_role"] == "DERIVED_E2220_ALL_TRAIN_FRAMES"
    assert archive["input_container_role"] == "DERIVED_E2218_ALL_TRAIN_FRAMES"
    assert archive["protected_access"] is False
    assert archive["raw_frames_preserved"] is True
    assert archive["original_MS_first_words_omitted"] is True
    assert archive["N_layout_K_and_individual_widths_supplied"] is True
    assert archive["base_model_parameter_changes"] == 0
    assert archive["fitting_vocabulary_additions"] == 0
    assert archive["offset_changes"] == archive["query_refits"] == 0
    assert archive["original_table_body_reads"] == 0
    assert archive["original_generation_sidecar_body_reads"] == 0
    assert archive["shared_actual_prefix_class_probabilities"] is True
    return reference.schema.projected(archive, split, folds, owned)


def trace(records, prior, index, offset, audit=False, budget=lambda: None):
    page = None
    output = []
    for record in records:
        if record["page"] != page:
            rows = fresh_model.AuditWordRows(prior) if audit else fresh_model.WordRows(prior)
            page = record["page"]
        rows.reset_context()
        for position, word in enumerate(record["text"].split(" ")):
            fresh = fresh_model.WordKernel(rows, index.compiled, len(word), audit)
            kernel = model.FrequencyKernel(fresh, index)
            vector = kernel.component_logs(word, offset)
            output.append(dict(locus=record["locus"], position=position,
                unknown=word not in index.stock, unknown_probability=fresh.adjusted(offset)[0],
                components=[float(value) if isfinite(value) else None for value in vector]))
            rows.observe_word(word)
        budget()
    return output


def reserve_fit(records, prior, index, offset, audit=False, budget=lambda: None):
    totals = Counter()
    for record in records:
        totals[record["group"]] += len(record["text"].split(" "))
    support = dict(words=sum(totals.values()), groups=len(totals))
    support["passes"] = support["words"] >= 200 and support["groups"] >= 6
    traced = trace(records, prior, index, offset, audit, budget)
    lookup = {row["locus"]:row["group"] for row in records}
    cases = [dict(weight=1000/totals[lookup[row["locus"]]]) for row in traced]
    vectors = [np.array([-np.inf if value is None else value for value in row["components"]])
               for row in traced]
    fitted = model.fit_frequency(cases, vectors)
    return dict(fitted, support=support, equal_group_word_denominators=dict(totals),
                trace=traced, records_sha256=reference.base.digest(records))


def draw(records, prior, index, offset, weights, seed, audit=False, budget=lambda: None):
    rng = Random(seed)
    page = None
    texts = []
    channels = [0, 0, 0]
    expected = []
    unknown = fallbacks = attempts = complements = 0
    for record in records:
        if record["page"] != page:
            rows = fresh_model.AuditWordRows(prior) if audit else fresh_model.WordRows(prior)
            page = record["page"]
        rows.reset_context()
        words = []
        for width in map(len, record["text"].split(" ")):
            fresh = fresh_model.WordKernel(rows, index.compiled, width, audit)
            kernel = model.FrequencyKernel(fresh, index)
            expected.append(fresh.adjusted(offset)[0])
            sampled = kernel.draw(offset, weights, rng)
            word = sampled["word"]
            rows.observe_word(word)
            words.append(word)
            channels[sampled["channel"]] += 1
            unknown += word not in index.stock
            fallbacks += sampled["lexical_fallback"]
            attempts += sampled["base_attempts"]
            complements += sampled["positive_complement"]
        texts.append(" ".join(words))
        budget()
    return dict(texts=texts, generated_unfamiliar=unknown, expected_unfamiliar=fsum(expected),
                channel_counts=channels, unsupported_class_fallbacks=fallbacks,
                base_attempts=attempts, positive_complement_fallbacks=complements)
