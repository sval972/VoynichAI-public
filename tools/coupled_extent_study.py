"""Reserve-fitted global vocabulary propensity with complete-N word production."""
from collections import Counter
from math import fsum, isfinite, log
from random import Random

from src.statistics import coupled_extent as model
from tools import E2222 as reference


def projected(archive, split, folds, owned):
    assert archive["source_role"] == "DERIVED_E2221_ALL_TRAIN_FRAMES"
    assert archive["input_container_role"] == "DERIVED_E2220_ALL_TRAIN_FRAMES"
    assert archive["protected_access"] is False
    assert archive["raw_frames_preserved"] is True
    assert archive["original_MS_first_words_omitted"] is True
    assert archive["N_layout_K_and_individual_widths_supplied"] is True
    assert archive["base_model_parameter_changes"] == archive["offset_changes"] == 0
    assert archive["fitting_vocabulary_additions"] == archive["query_refits"] == 0
    assert archive["original_table_body_reads"] == 0
    assert archive["original_generation_sidecar_body_reads"] == 0
    assert archive["fixed_reference_parameters_and_panels_preserved"] is True
    frames = reference.schema.projected(archive, split, folds, owned)
    assert all(1 <= len(row["text"]) <= 512 for records in frames.values() for row in records)
    return frames


def reserve_offset(records, prior, widths, stock, compiled, audit=False, budget=lambda: None):
    totals = Counter()
    for record in records:
        totals[record["group"]] += len(record["text"].split(" "))
    support = dict(words=sum(totals.values()), groups=len(totals))
    support["passes"] = support["words"] >= 200 and support["groups"] >= 6
    events, conditional, identities = [], [], []
    page = None
    for record in records:
        if record["page"] != page:
            rows = model.fixed.AuditWordRows(prior) if audit else model.fixed.WordRows(prior)
            page = record["page"]
        rows.reset_context()
        remaining = len(record["text"])
        for position, word in enumerate(record["text"].split(" ")):
            family = model.ExtentFamily(rows, stock, compiled, remaining, widths, audit)
            label = word not in stock
            weight = 1/totals[record["group"]]
            events.append((family.log_known, family.log_unknown, label, weight))
            identities.append([record["page"], record["locus"], position, remaining])
            # This second fit only reconstructs the already fixed within-width offset.
            kernel = family.kernel(len(word))
            conditional.append((kernel.log_known, kernel.log_unknown, label, weight))
            rows.observe_word(word)
            remaining -= len(word)+(len(word)<remaining)
        assert remaining == 0
        budget()
    fitted = model.fixed.fit_offset(events)
    fixed_check = model.fixed.fit_offset(conditional)
    return dict(fitted, support=support, equal_group_word_denominators=dict(totals),
        before_width_events=[[known if isfinite(known) else None,
                              unknown if isfinite(unknown) else None, label, weight]
                             for known,unknown,label,weight in events],
        before_width_identity_sha256=reference.base.digest(identities),
        records_sha256=reference.base.digest(records),
        conditional_offset_identity_check=fixed_check,
        current_target_width_supplied_to_global_events=False)


def trace(records, prior, widths, stock, compiled, joint_offset, conditional_offset,
          audit=False, budget=lambda: None):
    page = None
    output = []
    for record in records:
        if record["page"] != page:
            rows = model.fixed.AuditWordRows(prior) if audit else model.fixed.WordRows(prior)
            page = record["page"]
        rows.reset_context()
        remaining = len(record["text"])
        for position, word in enumerate(record["text"].split(" ")):
            family = model.ExtentFamily(rows, stock, compiled, remaining, widths, audit)
            offsets = (joint_offset, conditional_offset, conditional_offset)
            scores = [family.log_probability(word, kind, offset)/log(2)
                      for kind,offset in zip(model.MODELS, offsets, strict=True)]
            conditional = family.kernel(len(word)).log_probability(
                word, stock, conditional_offset)/log(2)
            unknown = [family.expected_unknown(kind, offset)
                       for kind,offset in zip(model.MODELS, offsets, strict=True)]
            expected_width = [family.expected_width(kind, offset)
                              for kind,offset in zip(model.MODELS, offsets, strict=True)]
            output.append(dict(locus=record["locus"], position=position,
                remaining_before_word=remaining, observed_width=len(word), unknown=word not in stock,
                scores=scores, conditional_spelling_bits=conditional,
                before_word_unknown=unknown, before_word_width_mean=expected_width))
            rows.observe_word(word)
            remaining -= len(word)+(len(word)<remaining)
        assert remaining == 0
        budget()
    return output


def draw(records, prior, widths, stock, compiled, kind, offset, seed,
         audit=False, budget=lambda: None):
    rng = Random(seed)
    page = None
    texts = []
    attempts = complements = unknown = word_total = 0
    expected_unknown = []
    for record in records:
        if record["page"] != page:
            rows = model.fixed.AuditWordRows(prior) if audit else model.fixed.WordRows(prior)
            page = record["page"]
        rows.reset_context()
        remaining = len(record["text"])
        words = []
        while remaining:
            if kind == "CONDITIONAL_RENEWAL":
                sampled = model.draw_conditional_renewal(
                    rows, stock, compiled, remaining, widths, offset, rng, audit)
                expected_unknown.append(sampled.pop("expected_unfamiliar"))
            else:
                family = model.ExtentFamily(rows, stock, compiled, remaining, widths, audit)
                expected_unknown.append(family.expected_unknown(kind, offset))
                sampled = family.draw(kind, offset, rng)
            word = sampled["word"]
            rows.observe_word(word)
            words.append(word)
            word_total += 1
            unknown += word not in stock
            attempts += sampled["base_attempts"]
            complements += sampled["positive_complement_fallback"]
            remaining -= len(word)+(len(word)<remaining)
        text = " ".join(words)
        assert len(text) == len(record["text"]) and "  " not in text
        assert len(words) <= (len(text)+1)//2
        texts.append(text)
        budget()
    return dict(texts=texts, generated_words=word_total, generated_unfamiliar=unknown,
                expected_unfamiliar=fsum(expected_unknown), base_attempts=attempts,
                positive_complement_fallbacks=complements)
