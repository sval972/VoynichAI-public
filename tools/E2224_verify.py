"""Rebuild readable selection using literal memory, masks and fitting Counters."""
from collections import Counter
from math import exp, fsum, isfinite, log
from pathlib import Path
import gc
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2224 as run
from tools.E2219_verify import independent_prior
from tools.E2221_verify import LiteralMemory
from src.statistics.stopped_extent_words import WordRows
from src.statistics.stopped_word_stock import forward_normalizer


def literal_trace(records, form_index, prior, counts, compiled, masks, dense_checks=None):
    stock = frozenset(counts)
    letters = prior.alphabet[:-1]
    rows = run.study.CounterWordRows(prior)
    memory = LiteralMemory()
    totals = Counter()
    for word, count in counts.items():
        totals[len(word)] += count
    events = []
    for record in records:
        rows.reset_context()
        for position, pair in enumerate(record["words"]):
            target = pair[form_index]
            width = len(target)
            fresh = run.study.FactoredVocabularyKernel(rows, compiled, width)
            if not events and dense_checks is not None:
                dense = forward_normalizer(rows, width)
                assert abs(dense-fresh.normalizer) < 1e-8
                harmonics, scales = WordRows.harmonics(rows, width)
                actual, actual_scales = rows.harmonics(width)
                assert max(np.max(abs(left-right)) for left, right in zip(harmonics, actual, strict=True)) < 1e-8
                assert max(abs(left-right) for left, right in zip(scales, actual_scales, strict=True)) < 1e-8
                dense_checks.append([record["order"], position])
            unknown = target not in stock
            fresh_log = fresh.log_probability(target, stock, 0.)
            _, normalizer = fresh.adjusted(0.)
            class_log = (fresh.log_unknown if unknown else fresh.log_known)-normalizer
            bank = memory.word_counts(width)
            exact_total = sum(count for word, count in bank.items() if (word not in stock) == unknown)
            exact = fresh_log
            if exact_total:
                hits = bank.get(target, 0)
                exact = class_log+log(hits/exact_total) if hits else -np.inf
            denominator_terms, numerator_terms = [], []
            if len(letters) > 1:
                for parent, count in sorted(bank.items()):
                    if parent not in masks:
                        masks[parent] = [np.array([
                            (parent[:site]+char+parent[site+1:]) in stock for char in letters], dtype=bool)
                            for site in range(width)]
                    differences = [site for site, (a, b) in enumerate(zip(parent, target, strict=True)) if a != b]
                    codes = [prior.index[char] for char in parent]
                    for site in range(width):
                        first = rows.a if site == 0 else rows.b if site == 1 else codes[site-2]
                        second = rows.b if site == 0 else codes[site-1]
                        values = rows.p[first, second, :rows.glyphs]*fresh.harmonics[width-site-1][second, :rows.glyphs]
                        values = values.copy()
                        values[codes[site]] = 0.
                        values /= fsum(values)
                        mask = ~masks[parent][site] if unknown else masks[parent][site]
                        denominator_terms.append(count*fsum(values[mask]))
                        if differences == [site]:
                            numerator_terms.append(count*float(values[prior.index[target[site]]]))
            total, hits = fsum(denominator_terms), fsum(numerator_terms)
            edited = fresh_log
            if total:
                edited = class_log+log(hits/total) if hits else -np.inf
            empirical = fresh_log if unknown else class_log+log(counts[target]/totals[width])
            vector = [fresh_log, edited, exact, empirical]
            events.append(dict(order=record["order"], position=position, unknown=unknown,
                unknown_probability=float(exp(fresh.log_unknown)),
                components=[float(value) if isfinite(value) else None for value in vector]))
            rows.observe_word(target)
            memory.observe(target, position+1 < len(record["words"]))
    return events


def reserve_fit(frames, held, form_index, prior, counts, compiled, masks, dense_checks):
    pages = sorted(page for page, rows in frames.items() if rows[0]["fold"] == (held+1)%5)
    traced, cases, totals, identities = [], [], {}, []
    for page in pages:
        events = literal_trace(frames[page], form_index, prior, counts, compiled, masks, dense_checks)
        totals[page] = len(events)
        cases.extend(dict(weight=1000/len(events)) for _ in events)
        traced.extend(events)
        identities.extend([page, row["order"], row["position"]] for row in events)
    vectors = [run.study.decoded(row["components"]) for row in traced]
    models = run.study.reuse.fit_mixtures(cases, [vector[:3] for vector in vectors])
    models["FREQUENCY"] = run.study.frequency.fit_frequency(cases, [vector[[0, 1, 3]] for vector in vectors])
    support = dict(words=len(traced), groups=len(pages))
    support["passes"] = support["words"] >= 200 and support["groups"] >= 6
    return dict(support=support, equal_page_word_denominators=totals, models=models,
        trace=[run.pack(row) for row in traced], event_identity_sha256=run.reference.study.digest(identities),
        shared_vocabulary_offset=0., offset_invariance_applies=True,
        fitting_frequency_sha256=run.reference.study.digest(sorted(counts.items())),
        positive_frequency_cells=len(counts),
        conditional_frequency_degrees=len(counts)-len({len(word) for word in counts}),
        fitting_word_occurrences=sum(counts.values()))


def verify(directory, owned=False):
    started = time.monotonic()
    receipts = []
    for phase in ("producer", "auditor"):
        receipt = run.load(directory+"/"+phase+"_complete.json")
        assert receipt["status"] == ("COMPLETE" if phase == "producer" else "AUDIT_PASS")
        assert all(run.files.digest(ROOT/path) == expected for path, expected in receipt["outputs"].items())
        journal = run.load(directory+"/"+phase+"_source_journal.json")
        assert receipt["sources_consumed"] == [journal["path"]]
        assert journal["sha256"] == (run.OWNED_SHA if owned else next(iter(run.SOURCE.values())))
        assert journal["role"] == ("OWNED_INVENTED_HISTORICAL" if owned else "DERIVED_E2219_HISTORICAL_PAIRED_FRAMES")
        assert 0 < receipt["seconds"] < run.HARD_SECONDS and receipt["peak_working_set_bytes"] < 768*1024**2
        receipts.append(receipt)
    assert receipts[0]["freeze_commit"] == receipts[1]["freeze_commit"]
    def output(path, phase=0, maximum=run.MAIN_BYTES):
        return run.read_archive(path, receipts[phase]["outputs"][path], maximum)
    result = output(directory+"/producer.json.gz")
    maximum = run.compare(result, output(directory+"/auditor_candidate.json.gz", 1))
    tables = output(directory+"/producer_model_tables.json.gz", maximum=run.TABLE_BYTES)
    maximum = run.compare(tables, output(directory+"/auditor_model_tables.json.gz", 1, run.TABLE_BYTES), "tables", maximum)
    expected = run.OWNED_TABLE_SHA if owned else run.TABLE_SHA
    assert result["original_table_reconstruction_sha256"] == expected
    assert run.files.digest(ROOT/directory/"producer_model_tables.json.gz") == expected
    assert result["source_role"] == "DERIVED_E2219_HISTORICAL_PAIRED_FRAMES"
    assert result["input_container_role"] == "DERIVED_E2209_HISTORICAL_PAIRED_FRAMES"
    assert result["protected_access"] is False and result["new_generation_cohorts"] == 0
    assert result["common_offset_invariant_contrasts_and_mixture_fits"] and result["common_vocabulary_offset"] == 0.
    assert result["original_spelling_parameter_changes"] == result["original_stock_changes"] == result["query_refits"] == 0
    frames, alphabet = run.reference.historical.projected(dict(result, alphabet=result["original_alphabet"]), owned)
    alphabet = tuple(char for char in alphabet if char != " ")+(" ",)
    assert list(alphabet) == result["model_alphabet"]
    book = {page:dict(forms={}) for page in frames}
    ntables = nreserve = nwords = 0
    dense_checks = []
    valid = True
    for held in range(5):
        fitting_pages = sorted(page for page, rows in frames.items() if rows[0]["fold"] not in (held, (held+1)%5))
        held_pages = sorted(page for page, rows in frames.items() if rows[0]["fold"] == held)
        for fi, form in enumerate(run.FORMS):
            original = [" ".join(pair[fi] for pair in record["words"])
                        for page in fitting_pages for record in frames[page]]
            prior, table = independent_prior([text+" " for text in original], alphabet)
            table = run.json.loads(run.files.encode(table))
            maximum = run.compare(table, tables[str(held)][form], "table", maximum)
            counts = Counter(word for text in original for word in text.split(" "))
            stock = frozenset(counts)
            info = dict(train=fitting_pages, held=held_pages, reserve=(held+1)%5,
                original_input_sha256=run.reference.study.digest(original),
                model_input_sha256=run.reference.study.digest([text+" " for text in original]),
                stock_sha256=run.reference.study.digest(sorted(stock)), stock_size=len(stock),
                original_symbols=sum(map(len, original)), added_final_EOS_events=len(original),
                model_symbols=prior.count, records=len(original))
            maximum = run.compare(info, result["fits"][str(held)][form], "fit_identity", maximum)
            compiled = run.study.factored.compile_stock(stock, alphabet)
            masks = {}
            fit = reserve_fit(frames, held, fi, prior, counts, compiled, masks, dense_checks)
            maximum = run.compare(fit, result["mixture_fits"][str(held)][form], "mixture_fit", maximum)
            valid &= fit["support"]["passes"]
            nreserve += fit["support"]["words"]
            if fit["support"]["passes"]:
                for page in held_pages:
                    traced = literal_trace(frames[page], fi, prior, counts, compiled, masks, dense_checks)
                    events = [run.pack(row, [value/log(2) for value in run.study.scores(row, fit["models"])]) for row in traced]
                    saved = result["ledger"][page]["forms"][form]
                    maximum = run.compare(events, saved["events"], page+"."+form, maximum)
                    assert saved["maximum_original_FRESH_delta"] < 1e-8
                    assert all(abs(row[5][3]-row[5][0]) < 1e-9 for row in events if row[2])
                    book[page]["forms"][form] = dict(events=events,
                        maximum_original_FRESH_delta=saved["maximum_original_FRESH_delta"])
                    nwords += len(events)
                    assert time.monotonic()-started < run.HARD_SECONDS and run.files.working_set() < 768*1024**2
            ntables += 1
            del prior, compiled, masks
            gc.collect()
    if valid:
        run.paired_accounting(frames, book)
        maximum = run.compare(book, result["ledger"], "paired_book", maximum)
        assessment = run.assess(book, True)
        maximum = run.compare(assessment, result["assessment"], "assessment", maximum)
    else:
        assert result["ledger"] == {}
        assessment = result["assessment"]
    assert run.verdict(assessment) == result["outcome"]
    package = sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert package < run.PACKAGE_BYTES
    proof = dict(status="PASS", outcome=result["outcome"], seconds=time.monotonic()-started,
        independent_tables=ntables, reserve_word_events=nreserve, query_word_events=nwords,
        paired_words=nwords//2, records=sum(len(rows) for rows in frames.values()),
        dense_first_word_normalizer_and_harmonic_checks=len(dense_checks),
        fitting_and_page_Counters_rebuilt=True, absolute_memory_addresses_rebuilt=True,
        literal_candidate_membership_masks_rebuilt=True, class_kernel_and_MAP_estimator_reused=True,
        maximum_delta=maximum, main_uncompressed_bytes=len(run.files.encode(result)),
        tables_uncompressed_bytes=len(run.files.encode(tables)), package_bytes=package,
        original_input_archive_reads=0, original_source_archive_reads=0,
        original_table_body_reads=0, original_generation_sidecar_body_reads=0,
        new_output_historical_text_reconstructed=True, protected_payload_reads=0,
        assessment=assessment, receipts=receipts)
    run.write(directory+"/independent_verification.json", proof)
    print({key:value for key, value in proof.items() if key not in ("assessment", "receipts")})


if __name__ == "__main__":
    verify(sys.argv[1], "/owned/" in sys.argv[1])
