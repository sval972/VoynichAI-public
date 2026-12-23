"""Calibrated historical control using the qualified fresh-identity return law."""
from collections import Counter
from hashlib import sha256
from math import exp, isfinite, log
from random import Random
import gzip

import numpy as np

from tools import E2228 as reference
from tools import readable_vocabulary as readable
from tools.E2209 import projected as original_frame_guards
from src.statistics import vocabulary_tilt as vocabulary
from src.statistics.factored_word_rows import FactoredWordRows, compile_stock
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory, MutationIndex, ReuseKernel
from tools.E2221_verify import LiteralMemory

FORMS = ("facs", "dipl")
MODELS = ("BASE", "HURDLE_FRESH")


class FreshHurdleKernel(reference.study.hurdle.HurdleKernel):
    """Use the existing vector of known-word masses for the same conditional law."""

    def fresh_draw(self, unknown, seen, pool, rng):
        if not unknown and not seen:
            fresh = self.kernel.fresh
            words = fresh.group["words"]
            keep = [i for i, word in enumerate(words) if word not in pool]
            assert keep
            logs = fresh.known_logs[keep]
            # The fixed-width normalizer cancels from all candidate weights.
            weights = np.exp(logs-np.max(logs))
            return rng.choices([words[i] for i in keep], weights=weights, k=1)[0]
        return super().fresh_draw(unknown, seen, pool, rng)


def draw(records, fit, offsets, model, seed, audit=False, budget=lambda:None):
    assert model in MODELS
    rng, page, texts, unfamiliar = Random(seed), None, [], 0
    for record in records:
        if record["page"] != page:
            rows = CounterWordRows(fit["prior"]) if audit else FactoredWordRows(fit["prior"])
            memory = LiteralMemory() if audit else Memory()
            page = record["page"]
        rows.reset_context()
        widths = [len(word) for word in record["text"].split(" ")]
        generated = []
        for position, width in enumerate(widths):
            fresh = FactoredVocabularyKernel(rows, fit["compiled"], width, audit)
            if model == "BASE":
                word, _, _ = fresh.draw(fit["vocabulary_offset"], fit["stock"], rng)
            else:
                kernel = ReuseKernel(fresh, memory, fit["light_index"], audit, include_substitutions=False)
                law = FreshHurdleKernel(kernel, fit["vocabulary_offset"], offsets,
                                       fit["substitution_weights"], audit)
                word = law.draw(rng)
            assert len(word) == width
            unfamiliar += word not in fit["stock"]
            rows.observe_word(word)
            memory.observe(word, position+1 < len(widths))
            generated.append(word)
        texts.append(" ".join(generated))
        budget()
    return dict(texts=texts, generated_unfamiliar=unfamiliar)


def selected_pages(frames):
    selected = []
    for fold in range(5):
        candidates = [page for page, rows in frames.items() if rows[0]["fold"] == fold]
        assert len(candidates) >= 4
        selected.extend(sorted(candidates, key=lambda page: (
            sha256(("E2229|" + page).encode("utf-8")).hexdigest(), page))[:4])
    return sorted(selected)


def projected(metadata, tables, owned):
    archive = metadata["readable"]
    assert archive["source_role"] == "DERIVED_E2224_HISTORICAL_PAIRED_FRAMES"
    assert archive["protected_access"] is False
    assert archive["first_source_words_omitted"] is True
    assert archive["original_paired_source_frames_preserved"] is True
    assert metadata["changed_model_parameters"] == metadata["new_rate_searches"] == metadata["new_generations"] == 0
    frames, original_alphabet = original_frame_guards(
        dict(archive, alphabet=archive["original_alphabet"]), owned)
    alphabet = tuple(archive["model_alphabet"])
    assert 2 <= len(alphabet) <= 256 and alphabet[-1] == " "
    assert len(set(alphabet)) == len(alphabet) and set(alphabet) == set(original_alphabet)
    assert all(1 <= len(word) <= 512 for records in frames.values()
               for row in records for pair in row["words"] for word in pair)
    ordered_tables = {str(fold):{form:tables["readable"][form][str(fold)] for form in FORMS}
                      for fold in range(5)}
    digest = sha256(gzip.compress(reference.files.encode(ordered_tables), mtime=0)).hexdigest()
    assert digest == archive["table_reconstruction_sha256"]
    if not owned:
        assert digest == "7e15bb08bbe09f0da3a884023b065f43ee1dab872012bf6463b6d24db8973fde"
        assert len(alphabet) == 124
    return archive, frames, alphabet


def records_for(frames, pages, form_index):
    return [dict(page=page, group=page, locus=str(row["order"]),
                 text=" ".join(pair[form_index] for pair in row["words"]),
                 fold=row["fold"], original_order=row["order"], run=row["run"],
                 line_sha256=row["line_sha256"], source_ids_sha256=row["source_ids_sha256"])
            for page in sorted(pages) for row in frames[page]]


def reserve(records, fit, audit=False, budget=lambda: None):
    totals = Counter()
    for row in records:
        totals[row["group"]] += len(row["text"].split(" "))
    support = dict(words=sum(totals.values()), groups=len(totals))
    support["passes"] = support["words"] >= 200 and support["groups"] >= 6
    class_events, return_events, identities = [], [], []
    page = None
    for record in records:
        if record["page"] != page:
            rows = CounterWordRows(fit["prior"]) if audit else FactoredWordRows(fit["prior"])
            memory = LiteralMemory() if audit else Memory()
            page = record["page"]
        rows.reset_context()
        words = record["text"].split(" ")
        for position, word in enumerate(words):
            fresh = FactoredVocabularyKernel(rows, fit["compiled"], len(word), audit)
            unknown = int(word not in fit["stock"])
            class_events.append([float(fresh.log_known), float(fresh.log_unknown),
                                 bool(unknown), 1/totals[record["group"]]])
            kernel = ReuseKernel(fresh, memory, fit["light_index"], audit, include_substitutions=False)
            pool, inside, outside = reference.study.hurdle.class_partition(kernel, unknown, audit)[:3]
            return_events.append(dict(unknown=unknown, inside=float(inside[0]), outside=float(outside[0]),
                                      seen=word in pool, weight=1/totals[record["group"]]))
            identities.append([record["locus"], position, unknown])
            rows.observe_word(word)
            memory.observe(word, position+1 < len(words))
        budget()
    class_fit = vocabulary.fit_offset(class_events)
    return_fit = reference.study.hurdle.fit_event_offsets(return_events)
    return dict(support=support, vocabulary=class_fit, classes=return_fit,
                class_events=[[k if isfinite(k) else None, u if isfinite(u) else None, y, w]
                              for k, u, y, w in class_events],
                events=[dict(row, inside=row["inside"] if isfinite(row["inside"]) else None,
                             outside=row["outside"] if isfinite(row["outside"]) else None) for row in return_events],
                equal_group_word_denominators=dict(totals),
                records_sha256=reference.study.reference.base.digest(records),
                event_identity_sha256=reference.study.reference.base.digest(identities))


def forecast(records, fit, offsets, audit=False, budget=lambda: None):
    output = []
    page = None
    for record in records:
        if record["page"] != page:
            rows = CounterWordRows(fit["prior"]) if audit else FactoredWordRows(fit["prior"])
            memory = LiteralMemory() if audit else Memory()
            page = record["page"]
        rows.reset_context()
        words = record["text"].split(" ")
        for position, word in enumerate(words):
            fresh = FactoredVocabularyKernel(rows, fit["compiled"], len(word), audit)
            kernel = ReuseKernel(fresh, memory, fit["light_index"], audit, include_substitutions=False)
            law = reference.study.hurdle.HurdleKernel(kernel, fit["vocabulary_offset"], offsets,
                                                     (.5, .25, .25), audit)
            unknown = int(word not in fit["stock"])
            pool, inside, outside = law.parts(unknown)
            adjusted = reference.study.hurdle.event_logs(inside[0], outside[0], offsets[unknown])
            output.append(dict(locus=record["locus"], position=position, unknown=bool(unknown),
                               seen=word in pool, BASE_return=exp(inside[0]),
                               HURDLE_return=exp(adjusted[0]),
                               unfamiliar_probability=fresh.adjusted(fit["vocabulary_offset"])[0],
                               scores=[float(fresh.log_probability(word, fit["stock"],
                                                 fit["vocabulary_offset"])/log(2)),
                                       float(law.log_probability(word)/log(2))]))
            rows.observe_word(word)
            memory.observe(word, position+1 < len(words))
        budget()
    return output


def score_panels(words):
    panels = {name:dict(n=0, sums=[0., 0.]) for name in ("FULL", "UNFAMILIAR", "FAMILIAR")}
    for word in words:
        for name in ("FULL", "UNFAMILIAR" if word["unknown"] else "FAMILIAR"):
            panels[name]["n"] += 1
            for i, value in enumerate(word["scores"]):
                panels[name]["sums"][i] += value
    return panels


def assessment(book, form_index, audit=False):
    base = reference.study.reference.base
    support = dict(records=sum(row["records"] for row in book.values()), groups=len(book),
                   within_pair_groups=sum(row["observed"][3] > 0 for row in book.values()),
                   adjacent_pair_groups=sum(row["observed"][6] > 0 for row in book.values()))
    support["passes"] = support["records"] >= 200 and min(
        support["groups"], support["within_pair_groups"], support["adjacent_pair_groups"]) >= 20
    support["near_pair_instances"] = sum(row["observed"][5] for row in book.values())
    support["near_positive_groups"] = sum(row["observed"][5] > 0 for row in book.values())
    support["passes"] = (support["passes"] and support["near_pair_instances"] >= 50 and
                         support["near_positive_groups"] >= 10)
    forecasts = {}
    for panel_index, panel in enumerate(("FULL", "UNFAMILIAR", "FAMILIAR")):
        cells = {page:row[panel] for page, row in book.items() if row[panel]["n"]}
        count = sum(row["n"] for row in cells.values())
        passes = count >= 150 and len(cells) >= 20
        values = {page:(row["sums"][1]-row["sums"][0])/row["n"] for page, row in cells.items()}
        forecasts[panel] = dict(n=count, groups=len(cells), passes=passes, HURDLE_BASE=(
            base.estimate(values, 2229100+10000*form_index+panel_index,
                          .01 if panel == "FULL" else .02, audit) if passes else dict(status="UNASSESSABLE")))
    generation = {}
    if support["passes"]:
        actual = np.mean([base.rates(row["observed"]) for row in book.values()], axis=0)
        for model in MODELS:
            draws = np.array([np.mean([base.rates(row["generation"][model][draw]["moments"])
                                      for row in book.values()], axis=0) for draw in range(19)])
            tests = {}
            for i, (metric, margin) in enumerate(zip(base.METRICS, base.MARGINS, strict=True)):
                low, high, mean = float(draws[:, i].min()), float(draws[:, i].max()), float(draws[:, i].mean())
                tests[metric] = dict(actual=float(actual[i]), mean=mean, range=[low, high],
                                     margin=margin, supplied=i == 0,
                                     passes=bool(low <= actual[i] <= high and abs(mean-actual[i]) <= margin))
            generation[model] = dict(tests=tests, joint=all(tests[m]["passes"] for m in base.METRICS[1:]))
    return dict(support=support, forecasts=forecasts, generation=generation)


def verdict(forms):
    if len(forms) != 2 or not all(data["assessment"]["support"]["passes"] for data in forms.values()):
        return "UNASSESSABLE_READABLE_GENERATION"
    tests = [data["assessment"]["generation"]["HURDLE_FRESH"]["tests"]["DISTINCT_PAIR"]
             for data in forms.values()]
    deficit = [row["actual"] > row["range"][1] and row["actual"]-row["mean"] > .005 for row in tests]
    if all(deficit):
        return "READABLE_NEAR_RELATIVE_DEFICIT_RECURS"
    if all(row["passes"] for row in tests):
        return "READABLE_NEAR_RELATIVES_ENCLOSED_WITHIN_MARGIN"
    return "MIXED_OR_OTHER_READABLE_NEAR_RELATIVE_FAILURE"


def evaluate(metadata, tables, audit, owned, budget, checkpoint, seal, save_generation):
    archive, frames, alphabet = projected(metadata, tables, owned)
    selected = selected_pages(frames)
    definitions, calibration = {}, {}
    for form_index, form in enumerate(FORMS):
        definitions[form], calibration[form] = {}, {}
        for fold in range(5):
            key = str(fold)
            prior, stock, info = readable.fitting(frames, alphabet, fold, form_index, audit)
            assert info == archive["fits"][form][key]
            assert reference.files.encode(prior.table) == reference.files.encode(tables["readable"][form][key])
            prior.p.flags.writeable = False
            fit = dict(prior=prior, stock=frozenset(stock), compiled=compile_stock(stock, alphabet),
                       light_index=MutationIndex(stock, alphabet, audit), vocabulary_offset=0.,
                       substitution_weights=(.5, .25, .25))
            reserved = [page for page, rows in frames.items() if rows[0]["fold"] == (fold+1)%5]
            calibration[form][key] = reserve(records_for(frames, reserved, form_index), fit, audit, budget)
            fitted = calibration[form][key]
            fit["vocabulary_offset"] = fitted["vocabulary"].get("offset")
            definitions[form][key] = dict(info=info, stock=sorted(stock), table=tables["readable"][form][key],
                                          vocabulary_offset=fit["vocabulary_offset"])
            del fit, prior
            checkpoint(dict(stage="RESERVE_FIT_COMPLETE", form=form, fold=fold, support=fitted["support"]))
    packet = dict(definitions=definitions, calibration=calibration, selected_pages=selected,
                  alphabet=list(alphabet), original_table_sha256=archive["table_reconstruction_sha256"],
                  new_vocabulary_intercepts=10, new_return_intercepts=20, slopes=1,
                  return_pseudo_events_per_class=2, return_pseudo_weight_each=1.,
                  reserve_weight="ONE_PER_SOURCE_EVENT", original_spelling_and_stock_changes=0)
    seal(packet)
    fingerprint = sha256(reference.files.encode(packet)).hexdigest()
    ready = all(row["support"]["passes"] and row["vocabulary"]["status"] == "FINITE_OFFSET" and
                all(cls["status"] == "FINITE_OFFSET" for cls in row["classes"].values())
                for form in calibration.values() for row in form.values())
    if not ready:
        return dict(outcome="UNASSESSABLE_READABLE_RESERVE", forms={}, reserve_gate=False,
                    source_role="DERIVED_E2225_HISTORICAL_PAIRED_FRAMES", protected_access=False)
    forms = {}
    for form_index, form in enumerate(FORMS):
        book = {}
        active_key = None
        for page in sorted(selected, key=lambda p:(frames[p][0]["fold"],p)):
            key = str(frames[page][0]["fold"])
            if key != active_key:
                prior, stock, info = readable.fitting(frames, alphabet, int(key), form_index, audit)
                assert info == definitions[form][key]["info"] and reference.files.encode(prior.table) == reference.files.encode(definitions[form][key]["table"])
                prior.p.flags.writeable = False
                fit = dict(prior=prior, stock=frozenset(stock), compiled=compile_stock(stock, alphabet),
                           light_index=MutationIndex(stock, alphabet, audit),
                           vocabulary_offset=definitions[form][key]["vocabulary_offset"],
                           substitution_weights=(.5, .25, .25))
                active_key = key
            offsets = [calibration[form][key]["classes"][str(c)]["offset"] for c in (0, 1)]
            records = records_for(frames, [page], form_index)
            words = forecast(records, fit, offsets, audit, budget)
            observed = reference.study.reference.base.moments(records, [row["text"] for row in records],
                                                              fit["stock"], audit)
            generations, strings = {}, {}
            for model_index, model in enumerate(MODELS):
                generations[model], strings[model] = [], []
                for draw in range(19):
                    generated = draw(records, fit, offsets, model,
                        222900000+100000*form_index+1000*selected.index(page)+100*model_index+draw, audit, budget)
                    texts = generated["texts"]
                    moments = reference.study.reference.base.moments(records, texts, fit["stock"], audit)
                    assert [moments[i] for i in (0, 1, 3, 6)] == [observed[i] for i in (0, 1, 3, 6)]
                    assert moments[2] == generated["generated_unfamiliar"]
                    generations[model].append(dict(moments=moments,
                        sha256=reference.study.reference.base.digest(texts),
                        generated_unfamiliar=generated["generated_unfamiliar"]))
                    strings[model].append(texts)
                    checkpoint(dict(stage="COHORT_COMPLETE", form=form, page=page, model=model, draw=draw))
            book[page] = dict(records=len(records), words=words, observed=observed, generation=generations,
                              fold=int(key), generation_output=save_generation(form, page, strings),
                              **score_panels(words))
            checkpoint(dict(stage="PAGE_COMPLETE", form=form, page=page, words=len(words)))
        forms[form] = dict(ledger=book, assessment=assessment(book, form_index, audit))
    assert fingerprint == sha256(reference.files.encode(packet)).hexdigest()
    return dict(outcome=verdict(forms), forms=forms, original_frames=frames,
                selected_pages=selected, alphabet=list(alphabet), source_info=archive["source_info"],
                source_role="DERIVED_E2225_HISTORICAL_PAIRED_FRAMES", protected_access=False,
                original_paired_source_frames_preserved=True, first_source_words_omitted=True,
                supplied_counts_widths_layout_alphabet=True, each_generator_uses_own_history=True,
                new_vocabulary_intercepts=10, new_return_intercepts=20, query_refits=0,
                numerical_cross_corpus_ranking=False, original_source_table_and_generation_body_reads=0)
