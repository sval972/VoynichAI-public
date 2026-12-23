"""TRAIN forecasts and own-history generation for the preselected hurdle laws."""
from collections import Counter
from hashlib import sha256
from math import exp, fsum, isfinite, log
from random import Random

import numpy as np

from src.statistics import return_hurdle as hurdle
from src.statistics.factored_word_rows import FactoredPrior, FactoredWordRows
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory, MutationIndex, ReuseKernel
from tools.E2221_verify import LiteralMemory
from tools import reused_recall_calibration as parameters
from tools import E2221 as reference

MODELS = ("BASE", "EXACT", "SUBSTITUTION", "HURDLE_FRESH", "HURDLE_SUBSTITUTION_IDENTITY")
GENERATORS = ("BASE", "HURDLE_FRESH", "HURDLE_SUBSTITUTION_IDENTITY")
CONTRASTS = (("HURDLE_FRESH_BASE", 3, 0),
             ("HURDLE_SUB_BASE", 4, 0),
             ("HURDLE_SUB_FRESH", 4, 3),
             ("HURDLE_SUB_SUB", 4, 2),
             ("HURDLE_SUB_EXACT", 4, 1))
VIEWS = parameters.VIEWS


def projected(metadata, tables, split, folds, audit=False, owned=False):
    """Keep the original frame identities and verify every frozen fitting input."""
    fits, packet = parameters.seal_models(metadata, tables, dict(groups=[]), split, owned)
    native = metadata["native"]
    assert native["raw_frames_preserved"] is True
    frames = {}
    for view in VIEWS:
        data = native["representations"][view]
        records = data["frames"]
        assert len({row["locus"] for row in records}) == len(records)
        for row in records:
            assert split[row["group"]]["split"] == "train"
            assert row["page"] in split[row["group"]]["pages"]
            assert row["fold"] == folds[row["group"]]
            words = row["text"].split(" ")
            assert 1 <= len(row["text"]) <= 512
            assert all(word and set(word) <= set(parameters.ALPHABET[:-1]) for word in words)
            indices = row["source_word_indices"]
            assert len(indices) == len(words) and all(index >= 1 for index in indices)
            assert indices == sorted(set(indices))
        if not owned:
            assert (len(records), sum(len(row["text"].split(" ")) for row in records)) == (
                (682, 5000) if view == "ZL_EVA" else (1575, 12676))
        for fit in fits[view]:
            held = fit["fold"]
            fitting = [row for row in records if row["fold"] not in (held, (held+1) % 5)]
            info = data["base_fits"][str(held)]
            texts = [row["text"] + " " for row in fitting]
            assert reference.base.digest(texts) == info["model_training_sha256"]
            prior = FactoredPrior(texts, parameters.ALPHABET, audit)
            assert np.max(abs(prior.p - fit["prior"].p)) < 1e-12
            prior.p.flags.writeable = False
            fit["prior"] = prior
            fit["light_index"] = fit.pop("index")
            calibration = data["calibration_fits"][str(held)]
            assert calibration["status"] == "FINITE_OFFSET" and calibration["support"]["passes"]
            fit["vocabulary_offset"] = calibration["offset"]
            old = data["mixture_fits"][str(held)]
            assert old["support"]["passes"]
            fit["substitution_weights"] = tuple(old["models"]["SUBSTITUTION"]["weights"])
            assert min(fit["substitution_weights"]) > 0
            packet["views"][view][str(held)].update(
                vocabulary_offset=fit["vocabulary_offset"],
                substitution_weights=list(fit["substitution_weights"]))
        frames[view] = records
    return frames, fits, packet


def reserve_fit(records, fit, audit=False, budget=lambda: None):
    totals = Counter()
    for row in records:
        totals[row["group"]] += len(row["text"].split(" "))
    support = dict(words=sum(totals.values()), groups=len(totals))
    support["passes"] = support["words"] >= 200 and support["groups"] >= 6
    events, identities = [], []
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
            parts = {unknown: hurdle.class_partition(kernel, unknown, audit)[:3]
                     for unknown, mass in enumerate((fresh.log_known, fresh.log_unknown)) if isfinite(mass)}
            unknown = int(word not in fit["stock"])
            pool, inside, outside = parts[unknown]
            events.append(dict(unknown=unknown, inside=float(inside[0]), outside=float(outside[0]),
                               seen=word in pool, weight=1/totals[record["group"]]))
            identities.append([record["locus"], position, unknown])
            rows.observe_word(word)
            memory.observe(word, position+1 < len(words))
        budget()
    fitted = hurdle.fit_event_offsets(events)
    return dict(support=support, classes=fitted, equal_group_word_denominators=dict(totals),
                records_sha256=reference.base.digest(records),
                event_identity_sha256=reference.base.digest(identities),
                events=[dict(row, inside=row["inside"] if isfinite(row["inside"]) else None,
                             outside=row["outside"] if isfinite(row["outside"]) else None) for row in events])


def forecast(records, fit, offsets, index, audit=False, budget=lambda: None):
    page = None
    result = []
    for record in records:
        if record["page"] != page:
            rows = CounterWordRows(fit["prior"]) if audit else FactoredWordRows(fit["prior"])
            memory = LiteralMemory() if audit else Memory()
            page = record["page"]
        rows.reset_context()
        words = record["text"].split(" ")
        for position, word in enumerate(words):
            fresh = FactoredVocabularyKernel(rows, fit["compiled"], len(word), audit)
            kernel = ReuseKernel(fresh, memory, index, audit)
            law = hurdle.HurdleKernel(kernel, fit["vocabulary_offset"], offsets,
                                     fit["substitution_weights"], audit)
            unknown = int(word not in fit["stock"])
            pool, inside, outside = law.parts(unknown)
            adjusted = hurdle.event_logs(inside[0], outside[0], offsets[unknown])
            scores = [
                fresh.log_probability(word, fit["stock"], fit["vocabulary_offset"]),
                kernel.log_probability(word, fit["vocabulary_offset"], fit["weights"]),
                kernel.log_probability(word, fit["vocabulary_offset"], fit["substitution_weights"]),
                law.log_probability(word),
                law.log_probability(word, True)]
            result.append(dict(locus=record["locus"], position=position, unknown=bool(unknown),
                               seen=word in pool,
                               uncalibrated_BASE=float(kernel.component_logs(word, 0.)[0]/log(2)),
                               BASE_return=exp(inside[0]),
                               HURDLE_return=exp(adjusted[0]),
                               scores=[float(value/log(2)) for value in scores]))
            rows.observe_word(word)
            memory.observe(word, position+1 < len(words))
        budget()
    return result


def draw(records, fit, offsets, index, model, seed, audit=False, budget=lambda: None):
    assert model in GENERATORS
    rng = Random(seed)
    page = None
    texts = []
    unfamiliar = 0
    for record in records:
        if record["page"] != page:
            rows = CounterWordRows(fit["prior"]) if audit else FactoredWordRows(fit["prior"])
            memory = LiteralMemory() if audit else Memory()
            page = record["page"]
        rows.reset_context()
        widths = [len(word) for word in record["text"].split(" ")]
        words = []
        for position, width in enumerate(widths):
            fresh = FactoredVocabularyKernel(rows, fit["compiled"], width, audit)
            if model == "BASE":
                word, _, _ = fresh.draw(fit["vocabulary_offset"], fit["stock"], rng)
            else:
                edited = model == "HURDLE_SUBSTITUTION_IDENTITY"
                kernel = ReuseKernel(fresh, memory, index, audit, include_substitutions=edited)
                law = hurdle.HurdleKernel(kernel, fit["vocabulary_offset"], offsets,
                                         fit["substitution_weights"], audit)
                word = law.draw(rng, edited)
            assert len(word) == width
            unfamiliar += word not in fit["stock"]
            rows.observe_word(word)
            memory.observe(word, position+1 < len(widths))
            words.append(word)
        texts.append(" ".join(words))
        budget()
    return dict(texts=texts, generated_unfamiliar=unfamiliar)


def score_panels(words):
    result = {name:dict(n=0, sums=[0. for _ in MODELS])
              for name in ("FULL", "UNFAMILIAR", "FAMILIAR")}
    for row in words:
        for name in ("FULL", "UNFAMILIAR" if row["unknown"] else "FAMILIAR"):
            result[name]["n"] += 1
            for index, value in enumerate(row["scores"]):
                result[name]["sums"][index] += value
    return result


def assess(book, view_index, audit=False):
    support = dict(records=sum(row["records"] for row in book.values()), groups=len(book),
                   within_pair_groups=sum(row["observed"][3] > 0 for row in book.values()),
                   adjacent_pair_groups=sum(row["observed"][6] > 0 for row in book.values()))
    support["passes"] = (support["records"] >= 200 and
                         min(support["groups"], support["within_pair_groups"],
                             support["adjacent_pair_groups"]) >= 20)
    forecasts = {}
    for panel_index, panel in enumerate(("FULL", "UNFAMILIAR", "FAMILIAR")):
        cells = {group:row[panel] for group,row in book.items() if row[panel]["n"]}
        count = sum(row["n"] for row in cells.values())
        passes = count >= 150 and len(cells) >= 20
        tests = {}
        for contrast_index, (name, plus, minus) in enumerate(CONTRASTS):
            values = {group:(row["sums"][plus]-row["sums"][minus])/row["n"]
                      for group,row in cells.items()}
            tests[name] = (reference.base.estimate(
                values, 2228100+100000*view_index+100*panel_index+contrast_index,
                .01 if panel == "FULL" else .02, audit) if passes else dict(status="UNASSESSABLE"))
        forecasts[panel] = dict(n=count, groups=len(cells), passes=passes, tests=tests)
    actual = np.mean([reference.base.rates(row["observed"]) for row in book.values()], axis=0)
    generation = {}
    for model in GENERATORS:
        draws = np.array([np.mean([reference.base.rates(row["generation"][model][draw]["moments"])
                                  for row in book.values()], axis=0) for draw in range(19)])
        tests = {}
        for index, (metric, margin) in enumerate(zip(reference.base.METRICS,
                                                    reference.base.MARGINS, strict=True)):
            low, high, mean = float(draws[:,index].min()), float(draws[:,index].max()), float(draws[:,index].mean())
            tests[metric] = dict(actual=float(actual[index]), mean=mean, range=[low,high],
                                 margin=margin, supplied=index == 0,
                                 passes=bool(low <= actual[index] <= high and abs(mean-actual[index]) <= margin))
        generation[model] = dict(tests=tests,
                                joint=all(tests[metric]["passes"] for metric in reference.base.METRICS[1:]))
    return dict(support=support, forecasts=forecasts, generation=generation)


def verdict(views):
    panels = [view["assessment"] for view in views.values()]
    if not all(panel["support"]["passes"] and
               all(panel["forecasts"][name]["passes"] for name in ("FULL", "UNFAMILIAR"))
               for panel in panels):
        return "UNASSESSABLE_RETURN_HURDLE"
    statuses = [panel["forecasts"]["UNFAMILIAR"]["tests"]["HURDLE_SUB_SUB"]["status"] for panel in panels]
    if all(status == "POSITIVE" for status in statuses):
        full = all(panel["forecasts"]["FULL"]["tests"]["HURDLE_SUB_BASE"]["status"] == "POSITIVE"
                   for panel in panels)
        if not full:
            return "UNFAMILIAR_REPAIR_FULL_BASE_GAIN_OPEN_OR_LOSS"
        joint = all(panel["generation"]["HURDLE_SUBSTITUTION_IDENTITY"]["joint"] for panel in panels)
        return ("UNFAMILIAR_REPAIR_PREDICTIVE_AND_CONDITIONAL_JOINT" if joint else
                "UNFAMILIAR_REPAIR_PREDICTIVE_ONLY")
    if all(status == "NEGATIVE" for status in statuses):
        return "EVENT_REFACTORING_WORSE_UNFAMILIAR"
    if all(status == "EQUIVALENT" for status in statuses):
        return "EVENT_REFACTORING_WITHIN_UNFAMILIAR_MARGIN"
    return "OPEN_OR_MIXED_EVENT_REFACTORING"


def group_record(records, fit, offsets, index, seed, previous_events, audit, budget, checkpoint):
    words = forecast(records, fit, offsets, index, audit, budget)
    lookup = {tuple(row[0]):row for row in previous_events}
    unfamiliar = [row for row in words if row["unknown"]]
    assert len(unfamiliar) == len(lookup)
    maximum = 0.
    for word in unfamiliar:
        parent = lookup[(word["locus"], word["position"])]
        assert word["seen"] == parent[1]
        maximum = max(maximum, abs(word["uncalibrated_BASE"]*log(2)-parent[7][0]),
                      abs(word["scores"][1]-word["scores"][0]-parent[8][0][0]),
                      abs(word["scores"][2]-word["scores"][0]-parent[8][1][0]))
    assert maximum < 1e-8
    observed = reference.base.moments(records, [row["text"] for row in records], fit["stock"], audit)
    generation, strings = {}, {}
    for model_index, model in enumerate(GENERATORS):
        generation[model], strings[model] = [], []
        for draw_index in range(19):
            generated = draw(records, fit, offsets, index, model,
                             seed+100*model_index+draw_index, audit, budget)
            texts = generated["texts"]
            moments = reference.base.moments(records, texts, fit["stock"], audit)
            assert [moments[i] for i in (0, 1, 3, 6)] == [observed[i] for i in (0, 1, 3, 6)]
            assert moments[2] == generated["generated_unfamiliar"]
            generation[model].append(dict(moments=moments, sha256=reference.base.digest(texts),
                                           generated_unfamiliar=generated["generated_unfamiliar"]))
            strings[model].append(texts)
            checkpoint(dict(stage="COHORT_COMPLETE", model=model, draw=draw_index))
    return dict(records=len(records), words=words, observed=observed, generation=generation,
                seed=seed, generation_sha256=reference.base.digest(strings),
                old_unfamiliar_BASE_and_mixture_maximum_delta=maximum, **score_panels(words)), strings


def evaluate(metadata, tables, split, folds, audit, owned, budget, checkpoint, seal, save_generation):
    frames, fits, packet = projected(metadata, tables, split, folds, audit, owned)
    fitted = {}
    # Every reserve fit is complete before the first held-word forecast.
    for view in VIEWS:
        fitted[view] = {}
        for fit in fits[view]:
            fold = fit["fold"]
            reserved = [row for row in frames[view] if row["fold"] == (fold+1) % 5]
            result = reserve_fit(reserved, fit, audit, budget)
            original = metadata["native"]["representations"][view]["mixture_fits"][str(fold)]
            assert result["records_sha256"] == original["records_sha256"]
            assert result["equal_group_word_denominators"] == original["equal_group_word_denominators"]
            fitted[view][str(fold)] = result
            checkpoint(dict(stage="RETURN_PROPENSITY_FIT", view=view, fold=fold,
                            support=result["support"]))
    model_packet = dict(original_models=packet, return_fits=fitted, new_event_intercepts=20,
                        prior_changes=0, stock_changes=0, vocabulary_offset_changes=0,
                        original_mixture_weight_changes=0, weight_scale="ONE_PER_PHYSICAL_RESERVE_GROUP",
                        pseudo_events_per_class=2, pseudo_weight_each=1.)
    ready = all(row["support"]["passes"] and all(
        cls["status"] == "FINITE_OFFSET" for cls in row["classes"].values())
        for data in fitted.values() for row in data.values())
    seal(model_packet)
    fingerprint = sha256(reference.files.encode(model_packet)).hexdigest()
    initial_priors = {view:[sha256(fit["prior"].p.tobytes()).hexdigest() for fit in values]
                      for view,values in fits.items()}
    if not ready:
        return dict(outcome="UNASSESSABLE_RETURN_HURDLE_RESERVE", views={}, model_fits=fitted,
                    source_role="DERIVED_E2225_NATIVE_TRAIN_FRAMES", protected_access=False,
                    reserve_gate=False, new_event_intercepts=20)
    views = {}
    for view_index, view in enumerate(VIEWS):
        book = {}
        groups = sorted({row["group"] for row in frames[view]})
        group_index = {group:i for i,group in enumerate(groups)}
        for fit in fits[view]:
            fold = fit["fold"]
            result = fitted[view][str(fold)]
            offsets = [result["classes"][str(unknown)]["offset"] for unknown in (0, 1)]
            index = MutationIndex(fit["stock"], parameters.ALPHABET, audit)
            selected = [group for group in groups if folds[group] == fold]
            for group in selected:
                records = [row for row in frames[view] if row["group"] == group]
                seed = 222800000+100000*view_index+1000*group_index[group]
                previous_events = metadata["native"]["representations"][view]["ledger"][group]["events"]
                current, strings = group_record(records, fit, offsets, index, seed, previous_events,
                                                 audit, budget, checkpoint)
                current["generation_output"] = save_generation(view, group, strings)
                current["fold"] = fold
                book[group] = current
                checkpoint(dict(stage="GROUP_COMPLETE", view=view, group=group, words=len(current["words"])))
            MutationIndex.profile.cache_clear()
        views[view] = dict(frames=frames[view], base_fits=metadata["native"]["representations"][view]["base_fits"],
                           return_fits=fitted[view], ledger=book, assessment=assess(book, view_index, audit))
    assert fingerprint == sha256(reference.files.encode(model_packet)).hexdigest()
    assert initial_priors == {view:[sha256(fit["prior"].p.tobytes()).hexdigest() for fit in values]
                              for view,values in fits.items()}
    return dict(outcome=verdict(views), views=views, model_fits=fitted,
                source_role="DERIVED_E2225_NATIVE_TRAIN_FRAMES", protected_access=False,
                original_MS_first_words_omitted=True, raw_frames_preserved=True,
                source_policy_counts=metadata["native"]["source_policy_counts"],
                supplied_counts_widths_layout_alphabet=True, each_generator_uses_own_history=True,
                original_priors_stocks_vocabulary_offsets_mixture_weights_unchanged=True,
                reserve_fit_sealed_before_held_forecasts=True, new_event_intercepts=20,
                query_refits=0, protected_or_raw_or_image_or_external_access=False,
                original_pre_E2225_input_table_and_generation_body_reads=0, unseen_fitting_fold_preserved=True)
