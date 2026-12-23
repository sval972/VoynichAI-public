"""Reconstruct finite-width forecasts, fitting tables and complete generated records."""
from collections import Counter
from math import exp, fsum, log
from pathlib import Path
from random import Random
from types import SimpleNamespace
import json
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2211 as run
from tools.E2206_independent import Law


def scalar_span(word, probabilities, pool, parameters):
    if not pool:
        return fsum(log(q) for q in probabilities)
    onset, persistence = parameters["onset"], parameters["persistence"]
    free, active = 1., {}
    answer = []
    for char, q in zip(word, probabilities, strict=True):
        starts = free*onset/len(pool)
        copied = {j: active.get(j, 0.)+starts for j, (letter, _) in enumerate(pool) if letter == char}
        fresh = free*(1-onset)*q
        scale = fresh+fsum(copied.values())
        following = {}
        stopped = fresh
        for j, mass in copied.items():
            if pool[j][1]:
                following[j+1] = following.get(j+1, 0.)+mass*persistence
                stopped += mass*(1-persistence)
            else:
                stopped += mass
        free = stopped/scale
        active = {j: mass/scale for j, mass in following.items()}
        assert abs(free+fsum(active.values())-1) < 1e-10
        answer.append(log(scale))
    return fsum(answer)


def scalar_mix(values, weights):
    terms = [log(weight)+value for value, weight in zip(values, weights, strict=True)
             if weight and np.isfinite(value)]
    largest = max(terms)
    return largest+log(fsum(exp(value-largest) for value in terms))


def scalar_width(width, remaining, counts):
    if remaining < 3:
        assert width == remaining
        return 0.
    assert width == remaining or 1 <= width <= remaining-2
    geometric = 1-2.0**(-(remaining-2))+2.0**(-remaining)
    denominator = fsum(counts[length] for length in range(1, remaining-1))+counts[remaining]+geometric
    numerator = log(counts[width]+2.0**(-width)) if counts[width] else -width*log(2)
    return numerator-log(denominator)


def scalar_group(records, indices, law, stock, width_counts, parameters, weights):
    panels = {name: dict(n=0, sums=[0.]*4) for name in ("FULL", "UNFAMILIAR", "FAMILIAR")}
    result = []
    page = None
    for index, record in zip(indices, records, strict=True):
        if page != record["page"]:
            counts, tape, history = Counter(), [], []
            page = record["page"]
        a = b = law.start
        remaining = len(record["text"])
        words = record["text"].split(" ")
        for wi, word in enumerate(words):
            cutoff = max(0, len(tape)-512)
            pool = [(letter, valid) for letter, valid in tape[cutoff:] if letter != " "]
            bank = Counter(value for value, begin, end in history if begin >= cutoff and len(value) == len(word))
            probabilities = []
            for char in word:
                c = law.index[char]
                row = law.row(a, b)
                letter_weights = [20*row[j]+counts[a, b, j] for j in range(law.start) if law.alphabet[j] != " "]
                numerator = 20*row[c]+counts[a, b, c]
                probabilities.append(numerator/fsum(letter_weights))
                counts[a, b, c] += 1
                a, b = b, c
            fresh = fsum(log(q) for q in probabilities)
            fragment = scalar_span(word, probabilities, pool, parameters)
            whole = fresh if not bank else log(bank[word]/sum(bank.values())) if bank[word] else -np.inf
            width = scalar_width(len(word), remaining, width_counts)
            scores = [(width+scalar_mix((fresh, fragment, whole), weights[name]["weights"]))/log(2)
                      for name in run.model.MODELS]
            unfamiliar = word not in stock
            category = "UNFAMILIAR" if unfamiliar else "FAMILIAR"
            panels[category]["n"] += 1
            for mi, score in enumerate(scores):
                panels[category]["sums"][mi] += score
                panels["FULL"]["sums"][mi] += score
            result.append([index, wi, unfamiliar, scores])
            begin = len(tape)
            tape.extend((letter, j+1 < len(word)) for j, letter in enumerate(word))
            history.append((word, begin, len(tape)))
            separator = wi+1 < len(words)
            if separator:
                c = law.index[" "]
                counts[a, b, c] += 1
                a, b = b, c
                tape.append((" ", False))
            remaining -= len(word)+separator
        assert remaining == 0
        panels["FULL"]["n"] += len(record["text"])
    return panels, result


def verify(directory, owned):
    start = time.monotonic()
    receipts = []
    for phase in ("producer", "auditor"):
        receipt = run.load(directory+"/"+phase+"_complete.json")
        journal = run.load(directory+"/"+phase+"_source_journal.json")
        assert receipt["status"] == ("COMPLETE" if phase == "producer" else "AUDIT_PASS")
        assert receipt["seconds"] < 900 and receipt["peak_working_set_bytes"] < 768*1024**2
        assert receipt["sources_consumed"] == [journal["path"]]
        assert all(run.files.digest(ROOT/path) == value for path, value in receipt["outputs"].items())
        if owned:
            assert journal["role"] == "OWNED_INVENTED_DERIVED" and journal["sha256"] == run.OWNED_SHA
        else:
            assert journal["role"] == "DERIVED_E2210_ALL_TRAIN_FRAMES"
            assert run.SOURCE == {journal["path"]: journal["sha256"]}
        receipts.append(receipt)
    assert receipts[0]["freeze_commit"] == receipts[1]["freeze_commit"]
    def output(path, phase_index):
        return run.read_archive(path, receipts[phase_index]["outputs"][path])
    main_path = directory+"/producer.json.gz"
    result = output(main_path, 0)
    candidate_path = directory+"/auditor_candidate.json.gz"
    run.compare(result, output(candidate_path, 1))
    table_path = directory+"/producer_model_tables.json.gz"
    tables = output(table_path, 0)
    run.compare(tables, output(directory+"/auditor_model_tables.json.gz", 1))
    assert result["source_role"] == "DERIVED_E2210_ALL_TRAIN_FRAMES"
    assert result["protected_access"] is False and result["N_and_layout_supplied"]
    assert result["original_MS_first_words_omitted"] and result["first_characters_word_widths_counts_predicted"]
    assert result["formatting_guaranteed_by_finite_width_process"]
    if owned:
        owned_layout = run.load(directory+"/invented_layout.json")
        split, folds = owned_layout["split"], owned_layout["folds"]
    else:
        split, folds = run.layout()
    projected = dict(result, source_role="DERIVED_E2208_ALL_TRAIN_FRAMES")
    run.projected(projected, split, folds, owned)
    records_checked = words_checked = tables_checked = cohorts_checked = replays = calibration_objectives = 0
    independent_views = {}
    for vi, view in enumerate(run.VIEWS):
        data = result["views"][view]
        frames = data["frames"]
        laws = {}
        for held in range(5):
            fitting = [r for r in frames if r["fold"] not in (held, (held+1)%5)]
            reserved = [r for r in frames if r["fold"] == (held+1)%5]
            targets = [r for r in frames if r["fold"] == held]
            law = Law([r["text"] for r in fitting], run.ALPHABET)
            width_counts = Counter(len(word) for r in fitting for word in r["text"].split(" "))
            stock = {word for r in fitting for word in r["text"].split(" ")}
            table = tables[view][str(held)]
            assert table["symbols"] == law.symbols
            run.compare(table["stock"], sorted(stock))
            run.compare(table["widths"], [[width, count] for width, count in sorted(width_counts.items())])
            independent_p = np.array([[law.row(a, b) for b in range(law.start+1)] for a in range(law.start+1)])
            assert np.max(np.abs(independent_p-np.array(table["spelling"]))) < 1e-12
            info = data["fits"][str(held)]
            for role, rows in (("train", fitting), ("calibration", reserved), ("held", targets)):
                assert info[role] == sorted({r["group"] for r in rows})
            assert info["fitting_sha256"] == run.digest(fitting) and info["calibration_sha256"] == run.digest(reserved)
            assert info["stock_sha256"] == run.digest(sorted(stock))
            symbols = Counter()
            for record in reserved:
                symbols[record["group"]] += len(record["text"])
            assert info["calibration_group_symbols"] == dict(symbols)
            assert len(symbols) >= 6 and sum(symbols.values()) >= 300
            params = info["parameters"]
            assert 0 < params["onset"] < 1 and 0 < params["persistence"] < 1
            assert len(params["trace"]) == 13
            assert params["trace"][0]["onset"] == .125 and params["trace"][0]["persistence"] == .5
            for trace in [params["trace"]]+[m["trace"] for m in info["models"].values() if m["trace"]]:
                assert len(trace) == 13
                assert all(b["objective"] >= a["objective"]-1e-7 for a, b in zip(trace, trace[1:]))
            for name, fit in info["models"].items():
                assert abs(fsum(fit["weights"])-1) < 1e-12
                assert all((weight > 0) == (j in run.model.SUBSETS[name]) for j, weight in enumerate(fit["weights"]))
            reserved_indices = [j for j, record in enumerate(frames) if record["fold"] == (held+1)%5]
            _, calibrated = scalar_group(reserved, reserved_indices, law, stock, width_counts, params, info["models"])
            pure_fragment = {name: dict(weights=[0., 1., 0.]) for name in run.model.MODELS}
            _, fragment_calibrated = scalar_group(reserved, reserved_indices, law, stock, width_counts, params, pure_fragment)
            objectives = {name: [] for name in run.model.MODELS}
            fragment_terms = []
            for observed, fragment_observed in zip(calibrated, fragment_calibrated, strict=True):
                index, wi, _, scores = observed
                record = frames[index]
                word_list = record["text"].split(" ")
                remaining = len(record["text"])-sum(len(word)+1 for word in word_list[:wi])
                width_log = scalar_width(len(word_list[wi]), remaining, width_counts)
                weight = 1000/symbols[record["group"]]
                for mi, name in enumerate(run.model.MODELS):
                    objectives[name].append(weight*(scores[mi]*log(2)-width_log))
                fragment_terms.append(weight*(fragment_observed[3][0]*log(2)-width_log))
            for name, fitted in info["models"].items():
                if fitted["trace"]:
                    objective = fsum(objectives[name])+fsum(log(w) for w in fitted["weights"] if w)
                    run.compare(fitted["trace"][-1]["objective"], objective)
                    calibration_objectives += 1
            fragment_objective = (fsum(fragment_terms)+log(params["onset"])+log(1-params["onset"])
                                  +log(params["persistence"])+log(1-params["persistence"]))
            run.compare(params["trace"][-1]["objective"], fragment_objective)
            calibration_objectives += 1
            scalar_law = SimpleNamespace(alphabet=run.ALPHABET, index={c: j for j, c in enumerate(run.ALPHABET)},
                                         start=len(run.ALPHABET), p=independent_p)
            laws[held] = law, scalar_law, width_counts, stock
            tables_checked += 1
        book = {}
        for group, saved in data["ledger"].items():
            indices = [j for j, record in enumerate(frames) if record["group"] == group]
            assert indices == saved["record_indices"]
            members = [frames[j] for j in indices]
            held = members[0]["fold"]
            law, scalar_law, width_counts, stock = laws[held]
            info = data["fits"][str(held)]
            panels, word_rows = scalar_group(members, indices, law, stock, width_counts,
                                             info["parameters"], info["models"])
            run.compare(saved["words"], word_rows)
            for name, panel in panels.items():
                run.compare(saved[name], panel)
            run.compare(saved["observed"], run.moments(members, [r["text"] for r in members], stock, True))
            generated = directory+"/generation/producer/"+saved["generation_key"]+".json.gz"
            sidecar = output(generated, 0)
            assert run.digest(sidecar) == saved["generation_sha256"]
            audited = directory+"/generation/auditor/"+saved["generation_key"]+".json.gz"
            assert sidecar == output(audited, 1)
            for mi, name in enumerate(run.model.MODELS):
                assert len(sidecar[name]) == run.DRAWS
                for j, text in enumerate(sidecar[name]):
                    strings = text.split("\n")
                    assert len(strings) == len(members)
                    assert run.digest(text) == saved["generation"][name][j]["sha256"]
                    run.compare(saved["generation"][name][j]["moments"], run.moments(members, strings, stock, True))
                    cohorts_checked += 1
                rng = Random(saved["seed"]+100*mi)
                page = None
                replay = []
                for record in members:
                    if page != record["page"]:
                        rows, memory = run.model.PageRows(scalar_law, True), run.model.Memory()
                        page = record["page"]
                    replay.append(run.model.draw_record(len(record["text"]), rows, memory,
                                  run.model.LengthLaw(width_counts), info["parameters"], info["models"][name]["weights"], rng))
                assert "\n".join(replay) == sidecar[name][0]
                replays += 1
            rebuilt = dict(saved)
            rebuilt.update(panels)
            rebuilt["words"] = word_rows
            book[group] = rebuilt
            records_checked += len(members)
            words_checked += len(word_rows)
        assessment = run.assess(book, vi, True)
        run.compare(data["assessment"], assessment)
        independent_views[view] = dict(assessment=assessment)
    assert result["outcome"] == run.verdict(independent_views)
    main_bytes, table_bytes = len(run.files.encode(result)), len(run.files.encode(tables))
    package = sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert main_bytes < 12*1024**2 and table_bytes < 8*1024**2 and package < 256*1024**2
    proof = dict(status="PASS", outcome=result["outcome"], independent_records=records_checked,
                 independent_words=words_checked, independent_tables=tables_checked,
                 independent_calibration_objectives=calibration_objectives,
                 complete_generated_group_cohorts=cohorts_checked, exact_preselected_group_replays=replays,
                 main_uncompressed_bytes=main_bytes, tables_uncompressed_bytes=table_bytes,
                 package_bytes=package, seconds=time.monotonic()-start,
                 actual_corpus_payload_reads=0, protected_payload_reads=0,
                 assessment=independent_views, receipts=receipts)
    run.write(directory+"/independent_verification.json", proof)
    print(json.dumps({key: value for key, value in proof.items() if key not in ("assessment", "receipts")}))


if __name__ == "__main__":
    directory = sys.argv[1] if len(sys.argv) > 1 else run.OUT
    verify(directory, "/owned/" in directory)
