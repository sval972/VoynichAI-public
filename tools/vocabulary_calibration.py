"""Reserve-fitted class odds and complete fixed-width word production."""
from collections import Counter
from math import exp, fsum, isfinite, log
from random import Random

from src.statistics import vocabulary_tilt as model
from tools import E2218 as previous


def projected(archive, split, folds, owned):
    assert archive["source_role"] == "DERIVED_E2217_ALL_TRAIN_FRAMES"
    assert archive["input_container_role"] == "DERIVED_E2216_ALL_TRAIN_FRAMES"
    assert archive["protected_access"] is False
    assert archive["raw_frames_preserved"] is True
    assert archive["N_layout_K_and_individual_widths_supplied"] is True
    assert archive["original_MS_first_words_omitted"] is True
    assert archive["original_nineteen_cohorts_exactly_replayed"] is True
    assert archive["model_parameter_changes"] == 0 and archive["fitting_vocabulary_additions"] == 0
    assert archive["original_table_body_reads"] == archive["original_generation_sidecar_body_reads"] == 0
    frames = previous.schema.projected(archive, split, folds, owned)
    assert all(1 <= len(row["text"]) <= 512 for rows in frames.values() for row in rows)
    return frames


def reserve_offset(records, prior, stock, compiled, audit=False, budget=lambda:None):
    totals = Counter()
    for record in records:
        totals[record["group"]] += len(record["text"].split(" "))
    support = dict(words=sum(totals.values()), groups=len(totals))
    support["passes"] = support["words"] >= 200 and support["groups"] >= 6
    events = []
    identities = []
    page = None
    for record in records:
        if record["page"] != page:
            rows = model.AuditWordRows(prior) if audit else model.WordRows(prior)
            page = record["page"]
        rows.reset_context()
        for offset, word in enumerate(record["text"].split(" ")):
            kernel = model.WordKernel(rows, compiled, len(word), audit)
            events.append((kernel.log_known, kernel.log_unknown, word not in stock,
                           1/totals[record["group"]]))
            identities.append([record["page"], record["locus"], offset])
            rows.observe_word(word)
        budget()
    fitted = model.fit_offset(events)
    return dict(fitted, support=support, equal_group_word_denominators=dict(totals),
                before_target_events=[[known if isfinite(known) else None,
                                      unknown if isfinite(unknown) else None,label,weight]
                                     for known,unknown,label,weight in events],
                event_identity_sha256=previous.base.digest(identities),
                records_sha256=previous.base.digest(records))


def trace(records, prior, stock, compiled, offset, audit=False, budget=lambda:None):
    page = None
    output = []
    for record in records:
        if record["page"] != page:
            rows = model.AuditWordRows(prior) if audit else model.WordRows(prior)
            page = record["page"]
        rows.reset_context()
        for wi,word in enumerate(record["text"].split(" ")):
            kernel = model.WordKernel(rows, compiled, len(word), audit)
            unknown, normalizer = kernel.adjusted(offset)
            fresh = model.word_log_probability(rows,word,kernel.normalizer)
            score = kernel.log_probability(word,stock,offset)
            flag = word not in stock
            assert abs(score-fresh-offset*flag+normalizer)<1e-9
            output.append([record["locus"],wi,flag,exp(kernel.log_unknown),
                           unknown,fresh/log(2),score/log(2)])
            rows.observe_word(word)
        budget()
    return output


def draw(records, prior, stock, compiled, offset, seed, audit=False, budget=lambda:None):
    rng = Random(seed)
    page = None
    output = []
    attempts = fallbacks = unknown = 0
    expected_unknown = []
    for record in records:
        if record["page"] != page:
            rows = model.AuditWordRows(prior) if audit else model.WordRows(prior)
            page = record["page"]
        rows.reset_context()
        words = []
        for width in map(len,record["text"].split(" ")):
            kernel = model.WordKernel(rows, compiled, width, audit)
            expected_unknown.append(kernel.adjusted(offset)[0])
            word, tried, fallback = kernel.draw(offset,stock,rng)
            assert len(word) == width
            rows.observe_word(word)
            words.append(word)
            attempts += tried
            fallbacks += fallback
            unknown += word not in stock
        output.append(" ".join(words))
        budget()
    return dict(texts=output,base_attempts=attempts,positive_complement_fallbacks=fallbacks,
                generated_unfamiliar=unknown,expected_unfamiliar=fsum(expected_unknown))
