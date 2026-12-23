"""Verify new-output event fits, dense word forecasts and generated accounting."""
from collections import Counter
from math import exp, fsum, isfinite, log
from pathlib import Path
from types import SimpleNamespace
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2228 as run
from src.statistics import vocabulary_tilt as words
from src.statistics import recall_score_decomposition as mass
from src.statistics.shared_vocabulary_reuse import ReuseKernel, MutationIndex
from src.statistics.factored_word_rows import FactoredPrior
from tools.E2221_verify import LiteralMemory

ALPHABET = run.study.parameters.ALPHABET


def base_event(fresh, memory, stock, unknown):
    bank = memory.word_counts(fresh.width)
    pool = frozenset(word for word in bank if int(word not in stock) == unknown)
    if not pool:
        return pool, -np.inf, 0.
    width_stock = fresh.group["words"] if fresh.group else ()
    universe = fresh.rows.glyphs**fresh.width - len(width_stock) if unknown else len(width_stock)
    if len(pool) == universe:
        return pool, 0., -np.inf
    _, normalizer = fresh.adjusted(0.)
    class_log = (fresh.log_unknown if unknown else fresh.log_known) - normalizer
    inside = words.log_sum([fresh.log_probability(word, stock, 0.) for word in sorted(pool)]) - class_log
    if inside < -1e-8:
        return pool, inside, mass.log_complement(inside)
    if unknown:
        excluded = set(width_stock) | set(pool)
        other = words.WordKernel(fresh.rows, words.compile_stock(excluded, ALPHABET), fresh.width, True)
        outside = other.log_unknown - fresh.log_unknown
    else:
        outside = words.log_sum([fresh.log_probability(word, stock, 0.)
                                for word in width_stock if word not in pool]) - class_log
    return pool, mass.log_complement(outside), outside


def check_fits(frames, definitions, fits, maximum, budget):
    count = 0
    for fold in range(5):
        key = str(fold)
        definition = definitions[key]
        fitting = [row for row in frames if row["fold"] not in (fold, (fold+1) % 5)]
        prior = FactoredPrior([row["text"]+" " for row in fitting], ALPHABET, True)
        assert np.max(abs(prior.p-np.array(definition["prior"]))) < 1e-12
        reserved = [row for row in frames if row["fold"] == (fold+1) % 5]
        saved = fits[key]
        assert saved["records_sha256"] == run.study.reference.base.digest(reserved)
        totals = Counter()
        for record in reserved:
            totals[record["group"]] += len(record["text"].split(" "))
        assert dict(totals) == saved["equal_group_word_denominators"]
        stock = frozenset(definition["stock"])
        compiled = words.compile_stock(stock, ALPHABET)
        dense = SimpleNamespace(p=np.array(definition["prior"]), start=len(ALPHABET),
                                alphabet=ALPHABET, index={char:i for i,char in enumerate(ALPHABET)})
        events, identities = [], []
        page = None
        for record in reserved:
            if record["page"] != page:
                rows = run.study.parameters.CounterForwardRows(dense)
                memory = LiteralMemory()
                page = record["page"]
            rows.reset_context()
            tokens = record["text"].split(" ")
            for position, word in enumerate(tokens):
                fresh = words.WordKernel(rows, compiled, len(word), True)
                unknown = int(word not in stock)
                pool, inside, outside = base_event(fresh, memory, stock, unknown)
                event = dict(unknown=unknown, inside=inside, outside=outside,
                             seen=word in pool, weight=1/totals[record["group"]])
                events.append(event)
                identities.append([record["locus"], position, unknown])
                rows.observe_word(word)
                memory.observe(word, position+1 < len(tokens))
            budget()
        assert run.study.reference.base.digest(identities) == saved["event_identity_sha256"]
        assert len(events) == len(saved["events"])
        for event, old in zip(events, saved["events"], strict=True):
            encoded = dict(event, inside=event["inside"] if isfinite(event["inside"]) else None,
                           outside=event["outside"] if isfinite(event["outside"]) else None)
            maximum = run.compare(encoded, old, "reserve_event", maximum)
        for unknown in (0, 1):
            selected = [row for row in events if row["unknown"] == unknown]
            cases = [(row["outside"], row["inside"], row["seen"], row["weight"]) for row in selected]
            cases += [(-log(2), -log(2), False, 1.), (-log(2), -log(2), True, 1.)]
            fit = words.fit_offset(cases)
            fit.update(actual_events=len(selected),
                       actual_informative=sum(isfinite(row["inside"]) and isfinite(row["outside"]) for row in selected),
                       actual_returns=sum(row["seen"] for row in selected),
                       actual_weight=fsum(row["weight"] for row in selected),
                       pseudo_events=2, pseudo_weight=2.)
            maximum = run.compare(fit, saved["classes"][str(unknown)], "return_fit", maximum)
            assert fit["status"] == "FINITE_OFFSET" and abs(fit["gradient"]) < 1e-9
            count += 1
    return count, maximum


def check_forecasts(records, definitions, fits, saved, maximum, budget):
    fold = str(saved["fold"])
    definition = definitions[fold]
    stock = frozenset(definition["stock"])
    compiled = words.compile_stock(stock, ALPHABET)
    prior = SimpleNamespace(p=np.array(definition["prior"]), start=len(ALPHABET),
                            alphabet=ALPHABET, index={char:i for i,char in enumerate(ALPHABET)})
    index = MutationIndex(stock, ALPHABET, True)
    offsets = [fits[fold]["classes"][str(unknown)]["offset"] for unknown in (0, 1)]
    output, page = [], None
    weights = definition["weights"]
    substitution = definition["substitution_weights"]
    for record in records:
        if record["page"] != page:
            rows = run.study.parameters.CounterForwardRows(prior)
            memory = LiteralMemory()
            page = record["page"]
        rows.reset_context()
        tokens = record["text"].split(" ")
        for position, word in enumerate(tokens):
            fresh = words.WordKernel(rows, compiled, len(word), True)
            kernel = ReuseKernel(fresh, memory, index, True)
            unknown = int(word not in stock)
            pool, inside, outside = base_event(fresh, memory, stock, unknown)
            seen = word in pool
            normalizer = float(np.logaddexp(outside, inside+offsets[unknown]))
            new_event = inside+offsets[unknown]-normalizer if seen else outside-normalizer
            original = kernel.component_logs(word, definition["vocabulary_offset"])
            old_sub = mass.mixture_mass(original, substitution)
            parts = run.study.hurdle.class_partition(kernel, unknown, True)
            selected = parts[1] if seen else parts[2]
            scores = [original[0], mass.mixture_mass(original, weights), old_sub,
                      original[0]+new_event-(inside if seen else outside),
                      old_sub+new_event-mass.mixture_mass(selected, substitution)]
            output.append(dict(locus=record["locus"], position=position, unknown=bool(unknown),
                               seen=seen, uncalibrated_BASE=float(kernel.component_logs(word,0.)[0]/log(2)),
                               BASE_return=exp(inside),
                               HURDLE_return=exp(inside+offsets[unknown]-normalizer),
                               scores=[float(value/log(2)) for value in scores]))
            rows.observe_word(word)
            memory.observe(word, position+1 < len(tokens))
        budget()
    maximum = run.compare(output, saved["words"], "dense_word_forecasts", maximum)
    MutationIndex.profile.cache_clear()
    return maximum


def verify(directory, owned=False):
    started, peak = time.monotonic(), 0
    def budget():
        nonlocal peak
        peak = max(peak, run.files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < run.HARD_SECONDS
    receipts = {phase:run.load(directory+"/"+phase+"_complete.json") for phase in ("producer","auditor")}
    assert receipts["producer"]["status"] == "COMPLETE" and receipts["auditor"]["status"] == "AUDIT_PASS"
    assert receipts["producer"]["freeze_commit"] == receipts["auditor"]["freeze_commit"]
    for receipt in receipts.values():
        assert all(run.files.digest(ROOT/path) == digest for path,digest in receipt["outputs"].items())
    p = receipts["producer"]
    result_path, model_path = directory+"/producer.json.gz", directory+"/producer_models.json.gz"
    result = run.read_archive(result_path, p["outputs"][result_path], run.MAIN_BYTES)
    packet = run.read_archive(model_path, p["outputs"][model_path], run.TABLE_BYTES)
    assert result["protected_access"] is False
    maximum, fitting_count, targets, cohorts = [0.,""], 0, 0, 0
    if result["outcome"] == "UNASSESSABLE_RETURN_HURDLE_RESERVE":
        assert result["reserve_gate"] is False and result["views"] == {}
    else:
        assert result["new_event_intercepts"] == 20 and result["query_refits"] == 0
        split,folds = (lambda layout:(layout["split"],layout["folds"]))(run.load(run.OWNED_LAYOUT)) if owned else run.study.parameters.custody.setup.layout_metadata()
        for view_index,view in enumerate(run.study.VIEWS):
            data = result["views"][view]
            frames = data["frames"]
            assert all(split[row["group"]]["split"] == "train" and row["fold"] == folds[row["group"]] for row in frames)
            definitions = packet["original_models"]["views"][view]
            count,maximum = check_fits(frames, definitions, data["return_fits"], maximum, budget)
            fitting_count += count
            rebuilt = {}
            for group,saved in data["ledger"].items():
                records = [row for row in frames if row["group"] == group]
                assert all(row["fold"] == saved["fold"] for row in records)
                maximum = check_forecasts(records, definitions, data["return_fits"], saved, maximum, budget)
                panels = {name:dict(n=0,sums=[0. for _ in run.study.MODELS])
                          for name in ("FULL","UNFAMILIAR","FAMILIAR")}
                for word in saved["words"]:
                    for name in ("FULL","UNFAMILIAR" if word["unknown"] else "FAMILIAR"):
                        panels[name]["n"] += 1
                        for index,value in enumerate(word["scores"]):
                            panels[name]["sums"][index] += value
                maximum = run.compare(panels,{name:saved[name] for name in panels},"forecast_panels",maximum)
                definition = definitions[str(saved["fold"])]
                stock = frozenset(definition["stock"])
                observed = run.study.reference.base.moments(records,[row["text"] for row in records],stock,True)
                assert observed == saved["observed"]
                path = directory+"/generation/producer/"+view+"/"+group+".json.gz"
                strings = run.read_archive(path,p["outputs"][path],run.GENERATION_BYTES)
                assert run.study.reference.base.digest(strings) == saved["generation_sha256"]
                assert p["outputs"][path] == saved["generation_output"]["sha256"]
                assert saved["generation_output"]["key"] == view+"/"+group
                for model in run.study.GENERATORS:
                    assert len(strings[model]) == 19
                    for draw,texts in enumerate(strings[model]):
                        assert len(texts) == len(records)
                        assert all([len(w) for w in text.split(" ")] ==
                                   [len(w) for w in record["text"].split(" ")]
                                   for text,record in zip(texts,records,strict=True))
                        moments = run.study.reference.base.moments(records,texts,stock,True)
                        old = saved["generation"][model][draw]
                        assert moments == old["moments"] and moments[2] == old["generated_unfamiliar"]
                        assert run.study.reference.base.digest(texts) == old["sha256"]
                        cohorts += 1
                rebuilt[group] = dict(saved,**panels)
                targets += len(saved["words"])
                budget()
            maximum = run.compare(run.study.assess(rebuilt,view_index,True),data["assessment"],"assessments",maximum)
        assert fitting_count == 20
        assert run.study.verdict(result["views"]) == result["outcome"]
    for phase in ("producer","auditor"):
        journal = [json.loads(line) for line in (ROOT/directory/(phase+"_source_journal.jsonl")).read_text().splitlines()]
        assert len(journal) == len({row["path"] for row in journal}) == 2
        assert [row["path"] for row in journal] == receipts[phase]["sources_consumed"]
        assert run.load(directory+"/"+phase+"_model_seal.json")["all_reserve_fits_before_held_forecast"] is True
    budget()
    proof = dict(status="PASS",owned=owned,seconds=time.monotonic()-started,peak_working_set_bytes=peak,
                 original_source_admissions=0,event_intercepts_recomputed=fitting_count,
                 dense_word_forecasts_recomputed=targets,all_generated_cohorts_recounted=cohorts,
                 maximum_delta=maximum,dense_Counter_rows_and_literal_memory=True,
                 probability_partition_and_existing_fit_inference_primitives_reused=True,
                 generated_text_moments_hashes_widths_and_group_statistics_rebuilt=True)
    run.write(directory+"/independent_verification.json",proof)
    return proof


if __name__ == "__main__":
    print(json.dumps(verify(sys.argv[1],"--owned" in sys.argv)))
