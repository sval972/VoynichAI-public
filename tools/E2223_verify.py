"""Reconstruct new outputs with dense prefix counts and forward word masses."""
from collections import Counter
from math import exp, expm1, fsum, isfinite, log
from pathlib import Path
from types import SimpleNamespace
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2223 as run
from tools.E2206_independent import Law
from tools.E2212_verify import extent_tables, width_log
from tools.E2216_verify import masses
from src.statistics.stopped_extent_words import ExtentLaw

ALPHABET = run.core.reference.ALPHABET


def logsum(values):
    peak = max(values, default=-np.inf)
    return peak+log(fsum(exp(value-peak) for value in values)) if isfinite(peak) else -np.inf


def stock_paths(stock):
    paths = {}
    for length in sorted({len(word) for word in stock}):
        paths[length] = np.array([[ALPHABET.index(char) for char in word]
                                 for word in sorted(stock) if len(word) == length], dtype=int)
    return paths


def raw_probability(snapshot, first, second, word):
    path = [first, second]+[ALPHABET.index(char) for char in word]+[26]
    return fsum(log(float(snapshot[a, b, c])) for a, b, c in zip(path, path[1:], path[2:]))


def class_masses(snapshot, first, second, remaining, paths):
    logs = masses(snapshot, (first, second), remaining)
    allowed = (*range(1, remaining-1), remaining)
    known, unknown = {}, {}
    for length in allowed:
        letters = paths.get(length)
        if letters is None:
            known[length], unknown[length] = -np.inf, logs[length-1]
            continue
        count = len(letters)
        terminal = np.full((count, 1), 26, dtype=int)
        a = np.concatenate((np.full((count, 1), first), np.full((count, 1), second), letters[:, :-1]), axis=1)
        b = np.concatenate((np.full((count, 1), second), letters), axis=1)
        c = np.concatenate((letters, terminal), axis=1)
        raw = np.log(snapshot[a, b, c]).sum(axis=1)
        known[length] = logsum(raw)
        difference = known[length]-logs[length-1]
        assert difference <= 1e-9
        if count == 26**length:
            unknown[length] = -np.inf
            known[length] = logs[length-1]
        else:
            # The complete mathematical fixture checks the rare-complement branch separately.
            assert difference < -1e-8, "independent complement would need positive exclusion"
            unknown[length] = logs[length-1]+log(-expm1(difference))
    return allowed, logs, known, unknown


def literal_trace(records, prior, stock, rho, width, partition, joint=None, conditional=None,
                  reserve=False):
    totals = Counter()
    for record in records:
        totals[record["group"]] += len(record["text"].split(" "))
    paths = stock_paths(stock)
    page = None
    output, events, conditional_events, identities = [], [], [], []
    for record in records:
        if record["page"] != page:
            counts = np.zeros_like(prior, dtype=np.int64)
            page = record["page"]
        first = second = 27
        remaining = len(record["text"])
        for position, word in enumerate(record["text"].split(" ")):
            snapshot = (20*prior+counts)/(20+counts.sum(axis=2, keepdims=True))
            allowed, logs, known, unknown = class_masses(snapshot, first, second, remaining, paths)
            raw_norm = logsum([logs[length-1] for length in allowed])
            log_known, log_unknown = logsum(list(known.values()))-raw_norm, logsum(list(unknown.values()))-raw_norm
            flag, length = word not in stock, len(word)
            if reserve:
                weight = 1/totals[record["group"]]
                events.append((log_known, log_unknown, flag, weight))
                conditional_events.append((known[length]-logs[length-1], unknown[length]-logs[length-1], flag, weight))
                identities.append([record["page"], record["locus"], position, remaining])
            else:
                global_weights = [float(np.logaddexp(known[n], unknown[n]+joint)) for n in allowed]
                global_norm = logsum(global_weights)
                raw = raw_probability(snapshot, first, second, word)
                local_norm = float(np.logaddexp(known[length], unknown[length]+conditional))
                spelling = raw+conditional*flag-local_norm
                renewal = [width_log(n, remaining, True, rho, width, partition) for n in allowed]
                scores = [(raw+joint*flag-global_norm)/log(2),
                          (logs[length-1]-raw_norm+spelling)/log(2),
                          (renewal[allowed.index(length)]+spelling)/log(2)]
                probabilities = [np.exp(np.array(global_weights)-global_norm),
                                 np.exp(np.array([logs[n-1] for n in allowed])-raw_norm),
                                 np.exp(renewal)]
                expected_unknown, expected_width = [], []
                for weights, offset in zip(probabilities, (joint, conditional, conditional), strict=True):
                    values = [exp(unknown[n]+offset-float(np.logaddexp(known[n], unknown[n]+offset)))
                              for n in allowed]
                    expected_unknown.append(fsum(weights*np.array(values)))
                    expected_width.append(fsum(weights*np.array(allowed)))
                output.append(dict(locus=record["locus"], position=position,
                    remaining_before_word=remaining, observed_width=length, unknown=flag,
                    scores=scores, conditional_spelling_bits=spelling/log(2),
                    before_word_unknown=expected_unknown, before_word_width_mean=expected_width))
            path = [first, second]+[ALPHABET.index(char) for char in word]+[26]
            np.add.at(counts, (path[:-2], path[1:-1], path[2:]), 1)
            first, second = path[-2:]
            remaining -= length+(length < remaining)
        assert remaining == 0
    if not reserve:
        return output
    fitted = run.study.model.fixed.fit_offset(events)
    support = dict(words=sum(totals.values()), groups=len(totals))
    support["passes"] = support["words"] >= 200 and support["groups"] >= 6
    return dict(fitted, support=support, equal_group_word_denominators=dict(totals),
        before_width_events=[[known if isfinite(known) else None, unknown if isfinite(unknown) else None,
                              label, weight] for known, unknown, label, weight in events],
        before_width_identity_sha256=run.base.digest(identities), records_sha256=run.base.digest(records),
        conditional_offset_identity_check=run.study.model.fixed.fit_offset(conditional_events),
        current_target_width_supplied_to_global_events=False)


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
        assert journal["role"] == ("OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2222_ALL_TRAIN_FRAMES")
        assert 0 < receipt["seconds"] < run.HARD_SECONDS and receipt["peak_working_set_bytes"] < 768*1024**2
        receipts.append(receipt)
    assert receipts[0]["freeze_commit"] == receipts[1]["freeze_commit"]
    def output(path, phase=0):
        return run.read_archive(path, receipts[phase]["outputs"][path])
    result = output(directory+"/producer.json.gz")
    maximum = run.base.compare(result, output(directory+"/auditor_candidate.json.gz", 1))
    tables = output(directory+"/producer_model_tables.json.gz")
    maximum = run.base.compare(tables, output(directory+"/auditor_model_tables.json.gz", 1), "tables", maximum)
    expected = run.OWNED_TABLE_SHA if owned else run.TABLE_SHA
    assert result["original_table_reconstruction_sha256"] == expected
    assert run.files.digest(ROOT/directory/"producer_model_tables.json.gz") == expected
    assert result["source_role"] == "DERIVED_E2222_ALL_TRAIN_FRAMES"
    assert result["input_container_role"] == "DERIVED_E2221_ALL_TRAIN_FRAMES"
    assert result["protected_access"] is False and result["original_table_body_reads"] == 0
    assert result["counts_widths_spaces_and_signs_predicted"] and result["N_and_layout_supplied"]
    cohorts = 3 if owned else 19
    assert result["cohorts_per_model"] == cohorts and result["qualification_owned"] == owned
    if owned:
        layout = run.load(directory+"/invented_layout.json")
        split, folds = layout["split"], layout["folds"]
    else:
        split, folds = run.schema.markers.aligned.edit.coverage.setup.layout_metadata()
    run.schema.projected(result, split, folds, owned)
    ntables = nreserve = nwords = nrecords = ncohorts = replays = 0
    summaries = {}
    for vi, view in enumerate(run.VIEWS):
        data, laws = result["views"][view], {}
        frames = data["frames"]
        for held in range(5):
            fitting = [row for row in frames if row["fold"] not in (held, (held+1)%5)]
            reserved = [row for row in frames if row["fold"] == (held+1)%5]
            counted = Law([row["text"]+" " for row in fitting], ALPHABET)
            prior = np.array([[counted.row(a, b) for b in range(28)] for a in range(28)])
            counts = Counter(len(word) for row in fitting for word in row["text"].split(" "))
            stock = {word for row in fitting for word in row["text"].split(" ")}
            rho, width, partition, moment, local = extent_tables(counts, len(fitting))
            table = tables[view][str(held)]
            assert np.max(abs(prior-np.array(table["spelling"]))) < 1e-12
            assert table["stock"] == sorted(stock) and table["rho"] == rho
            assert table["widths"] == [[length, count] for length, count in sorted(counts.items())]
            for name, values in (("partition", partition), ("count_moment", moment), ("local_expected", local)):
                assert np.max(abs(values[1:]/np.array(table[name])[1:]-1)) < 1e-9
            info = data["base_fits"][str(held)]
            assert info["model_training_sha256"] == run.base.digest([row["text"]+" " for row in fitting])
            assert info["stock_sha256"] == run.base.digest(sorted(stock))
            fit = literal_trace(reserved, prior, stock, rho, width, partition, reserve=True)
            maximum = run.base.compare(fit, data["global_fits"][str(held)], view+".fit."+str(held), maximum)
            conditional = data["calibration_fits"][str(held)]["offset"]
            assert abs(fit["conditional_offset_identity_check"]["offset"]-conditional) < 1e-8
            simple = SimpleNamespace(p=prior, alphabet=ALPHABET, start=27,
                                     index={char:i for i, char in enumerate(ALPHABET)})
            extent = ExtentLaw(dict(counts), len(fitting), 512)
            laws[held] = prior, simple, stock, rho, width, partition, fit, conditional, extent
            nreserve += sum(len(row["text"].split(" ")) for row in reserved)
            ntables += 1
        rebuilt = {}
        valid = all(law[6]["status"] == "FINITE_OFFSET" and law[6]["support"]["passes"] for law in laws.values())
        if valid:
            for gi, (group, saved) in enumerate(sorted(data["ledger"].items())):
                indices = [i for i, row in enumerate(frames) if row["group"] == group]
                assert indices == saved["record_indices"]
                records = [frames[i] for i in indices]
                prior, simple, stock, rho, width, partition, fit, conditional, extent = laws[records[0]["fold"]]
                words = literal_trace(records, prior, stock, rho, width, partition, fit["offset"], conditional)
                maximum = run.base.compare(words, saved["words"], view+"."+group+".words", maximum)
                panels = run.score_panels(words, records)
                for panel, value in panels.items():
                    maximum = run.base.compare(value, saved[panel], view+"."+group+"."+panel, maximum)
                observed = run.base.moments(records, [row["text"] for row in records], stock, True)
                assert observed == saved["observed"]
                strings = output(directory+"/generation/producer/"+saved["generation_key"]+".json.gz")
                assert strings == output(directory+"/generation/auditor/"+saved["generation_key"]+".json.gz", 1)
                assert run.base.digest(strings) == saved["generation_sha256"]
                assert sorted(strings) == sorted(run.MODELS)
                compiled = run.study.model.fixed.compile_stock(stock, ALPHABET)
                for mi, kind in enumerate(run.MODELS):
                    assert len(strings[kind]) == cohorts
                    for draw, text in enumerate(strings[kind]):
                        cell = saved["generation"][kind][draw]
                        assert run.base.digest(text) == cell["sha256"]
                        texts = text.split("\n")
                        assert len(texts) == len(records)
                        assert all(len(value) == len(record["text"]) and value and
                            not value.startswith(" ") and not value.endswith(" ") and "  " not in value
                            for value, record in zip(texts, records, strict=True))
                        moments = run.base.moments(records, texts, stock, True)
                        assert moments == cell["moments"]
                        assert moments[1] == cell["generated_words"] and moments[2] == cell["generated_unfamiliar"]
                        ncohorts += 1
                    draw = gi%cohorts
                    offset = fit["offset"] if kind == "JOINT" else conditional
                    replay = run.study.draw(records, simple, extent, stock, compiled, kind, offset,
                                            saved["seed"]+100*mi+draw, True)
                    assert "\n".join(replay.pop("texts")) == strings[kind][draw]
                    cell = saved["generation"][kind][draw]
                    maximum = run.base.compare(replay, {key:cell[key] for key in replay},
                                               view+"."+group+".replay."+kind, maximum)
                    replays += 1
                rebuilt[group] = dict(saved, **panels, words=words, observed=observed)
                nrecords += len(records)
                nwords += len(words)
                assert time.monotonic()-started < run.HARD_SECONDS
            assessment = run.assess(rebuilt, vi, True, cohorts)
            maximum = run.base.compare(assessment, data["assessment"], view+".assessment", maximum)
        else:
            assert data["ledger"] == {} and data["assessment"] == dict(support=dict(passes=False))
            assessment = data["assessment"]
        summaries[view] = dict(assessment=assessment)
    assert run.verdict(summaries) == result["outcome"]
    adequate = [name for name in run.MODELS if all(data["assessment"].get("generation", {}).get(
        name, {}).get("joint", False) for data in summaries.values())]
    assert adequate == result["adequate_laws"]
    assert result["adequacy_outcome"] == ("JOINT_ADEQUACY" if adequate else "NO_TESTED_JOINT_GENERATOR")
    package = sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert package < 128*1024**2
    proof = dict(status="PASS", outcome=result["outcome"], seconds=time.monotonic()-started,
        independent_tables=ntables, reserve_word_events=nreserve, query_word_events=nwords,
        query_records=nrecords, complete_cohorts_recounted=ncohorts, selected_audit_replays=replays,
        literal_dense_prefix_counts=True, raw_and_stock_masses_rebuilt=True,
        offset_optimizer_reused=True, original_input_archive_reads=0, original_table_body_reads=0,
        original_generation_sidecar_body_reads=0, protected_payload_reads=0,
        maximum_delta=maximum, main_uncompressed_bytes=len(run.files.encode(result)),
        tables_uncompressed_bytes=len(run.files.encode(tables)), package_bytes=package,
        assessment=summaries, receipts=receipts)
    run.write(directory+"/independent_verification.json", proof)
    print({key:value for key, value in proof.items() if key not in ("assessment", "receipts")})


if __name__ == "__main__":
    verify(sys.argv[1], "/owned/" in sys.argv[1])
