"""Rebuild new-output historical calibration, forecasts and generation accounting."""
from collections import Counter
from hashlib import sha256
from math import exp, isfinite, log
from pathlib import Path
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2229 as run
from src.statistics import vocabulary_tilt as words
from src.statistics import recall_score_decomposition as mass
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_word_rows import FactoredPrior, compile_stock
from tools.E2221_verify import LiteralMemory


def base_event(fresh, memory, stock, unknown, alphabet):
    pool = frozenset(word for word in memory.word_counts(fresh.width)
                     if int(word not in stock) == unknown)
    if not pool:
        return pool, -np.inf, 0.
    width_stock = fresh.group["words"] if fresh.group else ()
    universe = fresh.rows.glyphs**fresh.width-len(width_stock) if unknown else len(width_stock)
    if len(pool) == universe:
        return pool, 0., -np.inf
    _, normalizer = fresh.adjusted(0.)
    class_log = (fresh.log_unknown if unknown else fresh.log_known)-normalizer
    inside = words.log_sum([fresh.log_probability(word, stock, 0.) for word in sorted(pool)])-class_log
    if inside < -1e-8:
        return pool, inside, mass.log_complement(inside)
    if unknown:
        excluded = set(width_stock) | set(pool)
        other = FactoredVocabularyKernel(fresh.rows, compile_stock(excluded, alphabet), fresh.width, True)
        outside = other.log_unknown-fresh.log_unknown
    else:
        outside = words.log_sum([fresh.log_probability(word, stock, 0.)
                                for word in width_stock if word not in pool])-class_log
    return pool, mass.log_complement(outside), outside


def verify(directory):
    started, peak = time.monotonic(), 0
    def budget():
        nonlocal peak
        peak = max(peak, run.files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-started < run.HARD_SECONDS
    receipts = {phase:run.load(directory+"/"+phase+"_complete.json") for phase in ("producer","auditor")}
    assert receipts["producer"]["status"] == "COMPLETE" and receipts["auditor"]["status"] == "AUDIT_PASS"
    assert receipts["producer"]["freeze_commit"] == receipts["auditor"]["freeze_commit"]
    for receipt in receipts.values():
        assert all(run.files.digest(ROOT/path) == digest for path, digest in receipt["outputs"].items())
    p = receipts["producer"]
    path, model_path = directory+"/producer.json.gz", directory+"/producer_models.json.gz"
    result = run.read_archive(path, p["outputs"][path], run.MAIN_BYTES)
    packet = run.read_archive(model_path, p["outputs"][model_path], run.TABLE_BYTES)
    frames = result.get("original_frames")
    maximum = [0., ""]
    targets = reserve_words = cohorts = dense_checks = 0
    if result["outcome"] == "UNASSESSABLE_READABLE_RESERVE":
        assert result["forms"] == {} and result["reserve_gate"] is False
        failed = []
        for form in packet["calibration"].values():
            for fitted in form.values():
                cases = [[-np.inf if k is None else k, -np.inf if u is None else u, y, w]
                         for k, u, y, w in fitted["class_events"]]
                maximum = run.compare(words.fit_offset(cases), fitted["vocabulary"], "unassessable_class_fit", maximum)
                events = [dict(row, inside=-np.inf if row["inside"] is None else row["inside"],
                               outside=-np.inf if row["outside"] is None else row["outside"])
                          for row in fitted["events"]]
                maximum = run.compare(run.study.reference.study.hurdle.fit_event_offsets(events),
                                      fitted["classes"], "unassessable_return_fit", maximum)
                totals = fitted["equal_group_word_denominators"]
                assert fitted["support"]["words"] == sum(totals.values()) == len(cases) == len(events)
                assert fitted["support"]["groups"] == len(totals)
                adequate = sum(totals.values()) >= 200 and len(totals) >= 6
                assert adequate == fitted["support"]["passes"]
                failed.append(not adequate or fitted["vocabulary"]["status"] != "FINITE_OFFSET" or
                              any(cls["status"] != "FINITE_OFFSET" for cls in fitted["classes"].values()))
                reserve_words += len(events)
        assert any(failed)
    else:
        alphabet = tuple(result["alphabet"])
        assert run.study.selected_pages(frames) == packet["selected_pages"] == result["selected_pages"]
        rebuilt = {}
        for fi, form in enumerate(run.study.FORMS):
            book = result["forms"][form]["ledger"]
            for fold in range(5):
                key = str(fold)
                prior, stock, info = run.study.readable.fitting(frames, alphabet, fold, fi, True)
                definition = packet["definitions"][form][key]
                assert info == definition["info"] and run.files.encode(prior.table) == run.files.encode(definition["table"])
                assert sorted(stock) == definition["stock"]
                compiled = compile_stock(stock, alphabet)
                reserve_pages = [page for page, records in frames.items() if records[0]["fold"] == (fold+1)%5]
                reserved = run.study.records_for(frames, reserve_pages, fi)
                totals = Counter()
                for row in reserved:
                    totals[row["group"]] += len(row["text"].split(" "))
                fitted = packet["calibration"][form][key]
                assert dict(totals) == fitted["equal_group_word_denominators"]
                class_events, return_events, identities = [], [], []
                page = None
                for record in reserved:
                    if record["page"] != page:
                        rows, memory = CounterWordRows(prior), LiteralMemory()
                        page = record["page"]
                    rows.reset_context()
                    tokens = record["text"].split(" ")
                    for position, word in enumerate(tokens):
                        fresh = FactoredVocabularyKernel(rows, compiled, len(word), True)
                        unknown = int(word not in stock)
                        pool, inside, outside = base_event(fresh, memory, stock, unknown, alphabet)
                        weight = 1/totals[page]
                        class_events.append([float(fresh.log_known), float(fresh.log_unknown), bool(unknown), weight])
                        return_events.append(dict(unknown=unknown, inside=float(inside), outside=float(outside),
                                                  seen=word in pool, weight=weight))
                        identities.append([record["locus"], position, unknown])
                        rows.observe_word(word)
                        memory.observe(word, position+1 < len(tokens))
                        reserve_words += 1
                    budget()
                rebuilt_fit = dict(support=dict(words=sum(totals.values()), groups=len(totals), passes=True),
                    vocabulary=words.fit_offset(class_events),
                    classes=run.study.reference.study.hurdle.fit_event_offsets(return_events),
                    class_events=[[k if isfinite(k) else None, u if isfinite(u) else None, y, w]
                                  for k, u, y, w in class_events],
                    events=[dict(row, inside=row["inside"] if isfinite(row["inside"]) else None,
                                 outside=row["outside"] if isfinite(row["outside"]) else None)
                            for row in return_events],
                    equal_group_word_denominators=dict(totals),
                    records_sha256=run.study.reference.study.reference.base.digest(reserved),
                    event_identity_sha256=run.study.reference.study.reference.base.digest(identities))
                maximum = run.compare(rebuilt_fit, fitted, "reserve/"+form+"/"+key, maximum)
                offset = definition["vocabulary_offset"]
                assert offset == fitted["vocabulary"]["offset"]
                offsets = [fitted["classes"][str(c)]["offset"] for c in (0,1)]
                for page in result["selected_pages"]:
                    if frames[page][0]["fold"] != fold:
                        continue
                    records = run.study.records_for(frames, [page], fi)
                    rows, memory = CounterWordRows(prior), LiteralMemory()
                    output = []
                    for record in records:
                        rows.reset_context()
                        tokens = record["text"].split(" ")
                        for position, word in enumerate(tokens):
                            fresh = FactoredVocabularyKernel(rows, compiled, len(word), True)
                            if not output:
                                dense = words.WordKernel(rows, compiled, len(word), True)
                                assert abs(dense.normalizer-fresh.normalizer) < 1e-9
                                dense_checks += 1
                            unknown = int(word not in stock)
                            pool, inside, outside = base_event(fresh, memory, stock, unknown, alphabet)
                            seen = word in pool
                            denominator = float(np.logaddexp(outside, inside+offsets[unknown]))
                            new_event = (inside+offsets[unknown] if seen else outside)-denominator
                            base = fresh.log_probability(word, stock, offset)
                            output.append(dict(locus=record["locus"], position=position, unknown=bool(unknown),
                                seen=seen, BASE_return=exp(inside),
                                HURDLE_return=exp(inside+offsets[unknown]-denominator),
                                unfamiliar_probability=fresh.adjusted(offset)[0],
                                scores=[float(base/log(2)),
                                        float((base+new_event-(inside if seen else outside))/log(2))]))
                            rows.observe_word(word)
                            memory.observe(word, position+1 < len(tokens))
                            targets += 1
                        budget()
                    saved = book[page]
                    maximum = run.compare(output, saved["words"], "forecasts/"+form+"/"+page, maximum)
                    observed = run.study.reference.study.reference.base.moments(
                        records, [r["text"] for r in records], stock, True)
                    assert observed == saved["observed"]
                    generation_key = form+"/"+sha256(page.encode("utf-8")).hexdigest()
                    assert saved["generation_output"]["key"] == generation_key
                    generated_path = directory+"/generation/producer/"+generation_key+".json.gz"
                    generated = run.read_archive(generated_path,p["outputs"][generated_path],run.GENERATION_BYTES)
                    recomputed = {}
                    for model in run.study.MODELS:
                        recomputed[model] = []
                        for texts, old in zip(generated[model],saved["generation"][model],strict=True):
                            assert len(texts) == len(records)
                            assert [[len(w) for w in text.split(" ")] for text in texts] == [
                                [len(w) for w in record["text"].split(" ")] for record in records]
                            moments = run.study.reference.study.reference.base.moments(records,texts,stock,True)
                            assert old["moments"] == moments
                            assert old["sha256"] == run.study.reference.study.reference.base.digest(texts)
                            assert old["generated_unfamiliar"] == moments[2]
                            recomputed[model].append(old)
                            cohorts += 1
                    rebuilt[page] = dict(saved, words=output, observed=observed, generation=recomputed,
                                         **run.study.score_panels(output))
            maximum = run.compare(run.study.assessment(rebuilt,fi,True),
                                  result["forms"][form]["assessment"],"assessment/"+form,maximum)
            rebuilt = {}
        assert run.study.verdict(result["forms"]) == result["outcome"]
    proof = dict(status="PASS", seconds=time.monotonic()-started, peak_working_set_bytes=peak,
                 maximum_delta=maximum, reserve_word_events=reserve_words, held_word_forecasts=targets,
                 cohort_accounting=cohorts, dense_first_target_checks=dense_checks,
                 original_source_admissions=0,
                 reserve_unassessable_packet_consistency_only=result["outcome"] == "UNASSESSABLE_READABLE_RESERVE",
                 fitting_class_kernel_fit_solver_and_inference_primitives_reused=True)
    run.write(directory+"/independent_verification.json",proof)
    return proof


if __name__ == "__main__":
    print(json.dumps(verify(sys.argv[1])))
