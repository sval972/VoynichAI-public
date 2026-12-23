"""Proper complete-word selection contrasts on the preserved historical frames."""
from collections import Counter
from math import isfinite

import numpy as np

from src.statistics import factored_word_rows as factored
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics import shared_vocabulary_reuse as reuse
from src.statistics import fitting_word_frequency as frequency
from tools import E2219 as reference

FORMS = reference.study.FORMS
MODELS = ("BASE", "EXACT", "SUBSTITUTION", "FREQUENCY")


def projected(archive, owned):
    assert archive["source_role"] == "DERIVED_E2209_HISTORICAL_PAIRED_FRAMES"
    assert archive["input_container_role"] == "DERIVED_E2198_HISTORICAL_PAIRED_FRAMES"
    assert archive["protected_access"] is False
    for key in ("first_source_words_omitted", "original_paired_source_frames_preserved",
                "original_case_Unicode_marks_internal_space_encoding_preserved",
                "word_widths_alphabet_counts_layout_supplied", "word_frozen_page_rows"):
        assert archive[key] is True
    assert archive["original_source_archives_opened"] == 0
    assert archive["original_table_body_reads"] == archive["original_generation_sidecar_body_reads"] == 0
    # Reuse the original generic frame guards, with the original sorted alphabet key.
    packet = dict(archive, alphabet=archive["original_alphabet"])
    frames, original_alphabet = reference.historical.projected(packet, owned)
    alphabet = tuple(char for char in original_alphabet if char != " ")+(" ",)
    assert list(alphabet) == archive["model_alphabet"] and len(alphabet) <= 256
    assert all(1 <= len(word) <= 512 for records in frames.values()
               for row in records for pair in row["words"] for word in pair)
    return frames, alphabet


def fitting_index(frames, alphabet, held, form_index, audit=False):
    records = [row for page in sorted(frames) for row in frames[page]
               if row["fold"] not in (held, (held+1)%5)]
    if audit:
        counts = {}
        for record in records:
            for pair in record["words"]:
                word = pair[form_index]
                counts[word] = counts.get(word, 0)+1
    else:
        counts = Counter(pair[form_index] for record in records for pair in record["words"])
    return frequency.FrequencyIndex(counts, alphabet)


def page_trace(records, form_index, prior, index, mutation, audit=False,
               offset=0., budget=lambda:None):
    rows = CounterWordRows(prior) if audit else factored.FactoredWordRows(prior)
    memory = reuse.Memory()
    events = []
    for record in records:
        rows.reset_context()
        for position, pair in enumerate(record["words"]):
            word = pair[form_index]
            fresh = FactoredVocabularyKernel(rows, index.compiled, len(word), audit)
            kernel = reuse.ReuseKernel(fresh, memory, mutation, audit)
            components = kernel.component_logs(word, offset)
            empirical = frequency.FrequencyKernel(fresh, index).component_logs(word, offset)[2]
            values = [*components, empirical]
            events.append(dict(order=record["order"], position=position,
                unknown=word not in index.stock,
                unknown_probability=float(np.exp(fresh.log_unknown)),
                components=[float(value) if isfinite(value) else None for value in values]))
            rows.observe_word(word)
            memory.observe(word, position+1 < len(record["words"]))
        budget()
    return events


def decoded(values):
    return np.array([-np.inf if value is None else value for value in values])


def reserve_fit(frames, held, form_index, prior, index, mutation, audit=False, budget=lambda:None):
    pages = [page for page, rows in frames.items() if rows[0]["fold"] == (held+1)%5]
    events, cases, totals, identities = [], [], {}, []
    for page in sorted(pages):
        traced = page_trace(frames[page], form_index, prior, index, mutation, audit, budget=budget)
        totals[page] = len(traced)
        cases.extend(dict(weight=1000/len(traced)) for _ in traced)
        events.extend(traced)
        identities.extend([page, row["order"], row["position"]] for row in traced)
    vectors = [decoded(row["components"]) for row in events]
    fits = reuse.fit_mixtures(cases, [vector[:3] for vector in vectors])
    fits["FREQUENCY"] = frequency.fit_frequency(cases, [vector[[0, 1, 3]] for vector in vectors])
    support = dict(words=len(events), groups=len(pages))
    support["passes"] = support["words"] >= 200 and support["groups"] >= 6
    return dict(support=support, equal_page_word_denominators=totals, models=fits,
        trace=events, event_identity_sha256=reference.study.digest(identities),
        shared_vocabulary_offset=0., offset_invariance_applies=True)


def scores(event, fits):
    vector = decoded(event["components"])
    result = [reuse.log_mixture(vector[:3], fits[name]["weights"])
              for name in MODELS[:3]]
    result.append(reuse.log_mixture(vector[[0, 1, 3]], fits["FREQUENCY"]["weights"]))
    return result
