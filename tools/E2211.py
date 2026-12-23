"""Compare joint causal word/fragment production at a common finite record extent."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import comb, fsum
from pathlib import Path
from random import Random
import gzip
import io
import json
import shutil
import subprocess
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import two_scale_reuse as model
from tools import prepare_unit_edit_reference as files
from tools.E2194_span import SignLaw

SOURCE = {"results/E2210/producer.json.gz": "7dc6b7cb7b511a6f25beeb5bd7c6b25021559b4fcf6b07dc3a7b0f268a5eb2dd"}
OWNED_SOURCE = "results/E2210/owned/1795086982970376300/producer.json.gz"
OWNED_SHA = "610c67530e7eac0997329eb2fe3d05c65318846583eff39e08d176f73d1f056d"
OWNED_LAYOUT = "results/E2210/owned/1795086982970376300/invented_layout.json"
OUT = "results/E2211"
REG = "data/metadata/E2211_registration.json"
CODE = "tools/E2211.py"
PROTOCOL = "experiments/E2211_TWO_SCALE_PRODUCTION_PROTOCOL.md"
VIEWS = ("ZL_EVA", "IT_EVA")
ALPHABET = tuple("abcdefghijklmnopqrstuvwxyz ")
DRAWS = 19
HARD_SECONDS = 900
GUARD = 1e-9
CONTRASTS = (("TWO_ROW", 3, 0), ("TWO_FRAGMENT", 3, 1), ("TWO_WORD", 3, 2),
             ("FRAGMENT_ROW", 1, 0), ("WORD_ROW", 2, 0))
METRICS = ("WORDS_PER_RECORD", "UNFAMILIAR", "EXACT_PAIR", "DISTINCT_PAIR", "ADJACENT_EXACT_PAIR")
MARGINS = (.2, .02, .002, .005, .002)


def load(path):
    return json.loads((ROOT/path).read_text(encoding="utf8"))


def write(path, value, compressed=False):
    data = files.encode(value)
    assert b"NaN" not in data and b"Infinity" not in data
    if compressed:
        data = gzip.compress(data, mtime=0)
    destination = ROOT/path
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(data)


def digest(value):
    return sha256(files.encode(value)).hexdigest()


def read_archive(path, expected):
    raw = (ROOT/path).read_bytes()
    assert len(raw) < 16*1024**2 and sha256(raw).hexdigest() == expected
    with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
        payload = stream.read(16*1024**2+1)
    assert len(payload) < 16*1024**2
    return json.loads(payload)


def layout(owned=False):
    if owned:
        packet = load(OWNED_LAYOUT)
        return packet["split"], packet["folds"]
    return load("data/metadata/folio_split.json"), load("data/metadata/E005_development_folds.json")["folds"]


def projected(archive, split, folds, owned=False):
    assert archive["protected_access"] is False
    assert archive["source_role"] == "DERIVED_E2208_ALL_TRAIN_FRAMES"
    assert set(archive["views"]) == set(VIEWS)
    frames = {}
    for vi, view in enumerate(VIEWS):
        records = archive["views"][view]["frames"]
        identities = set()
        for record in records:
            group = record["group"]
            assert split[group]["split"] == "train"
            assert record["fold"] == folds[group] and record["page"] in split[group]["pages"]
            assert record["locus"].startswith(record["page"]+".")
            identity = record["page"], record["locus"]
            assert identity not in identities
            identities.add(identity)
            text = record["text"]
            assert text and set(text) <= set(ALPHABET)
            assert not text.startswith(" ") and not text.endswith(" ") and "  " not in text
            indices = record["source_word_indices"]
            assert len(indices) == len(text.split(" ")) and indices == sorted(set(indices)) and min(indices) >= 1
        assert len(records) == (682, 1575)[vi]
        assert sum(len(r["text"].split(" ")) for r in records) == (5000, 12676)[vi]
        assert len({r["group"] for r in records}) == ((45, 45) if owned else (43, 45))[vi]
        assert records == sorted(records, key=lambda r: (r["page"], r["start"], r["locus"]))
        frames[view] = records
    return frames


def calibration(records, law, audit):
    sizes = Counter()
    for record in records:
        sizes[record["group"]] += len(record["text"])
    assert len(sizes) >= 6 and sum(sizes.values()) >= 300
    pages = defaultdict(list)
    for record in records:
        pages[record["page"]].append(record)
    cases = []
    for members in pages.values():
        rows, memory = model.PageRows(law, audit), model.Memory()
        for record in members:
            current = model.record_cases(record, rows, memory)
            for case in current:
                case["weight"] = 1000/sizes[record["group"]]
            cases.extend(current)
    return cases, dict(sizes)


def fitted(records, held, audit, budget):
    fitting = [r for r in records if r["fold"] not in (held, (held+1)%5)]
    reserved = [r for r in records if r["fold"] == (held+1)%5]
    targets = [r for r in records if r["fold"] == held]
    groups = [set(r["group"] for r in rows) for rows in (fitting, reserved, targets)]
    assert all(groups) and not any(groups[i] & groups[j] for i in range(3) for j in range(i))
    law = SignLaw([r["text"] for r in fitting], ALPHABET, audit)
    stock = {word for r in fitting for word in r["text"].split(" ")}
    widths = Counter(len(word) for r in fitting for word in r["text"].split(" "))
    lengths = model.LengthLaw(widths)
    cases, sizes = calibration(reserved, law, audit)
    parameters = model.fit_fragment(cases, ALPHABET, budget, audit)
    components = []
    for case in cases:
        vector, _ = model.word_components(case["word"], case["q"], case["pool"], case["counts"],
                                         ALPHABET, parameters, audit)
        components.append(vector)
    weights = {name: model.fit_weights(cases, components, name) for name in model.MODELS}
    info = dict(train=sorted(groups[0]), calibration=sorted(groups[1]), held=sorted(groups[2]),
                fitting_sha256=digest(fitting), calibration_sha256=digest(reserved),
                stock_sha256=digest(sorted(stock)), calibration_group_symbols=sizes,
                parameters=parameters, models=weights)
    tables = dict(spelling=law.p.tolist(), symbols=law.count, widths=[[length, count] for length, count in sorted(widths.items())], stock=sorted(stock))
    budget()
    return law, lengths, stock, parameters, weights, info, tables


def moments(records, texts, stock, audit=False):
    totals = [0]*8
    previous = None
    previous_page = None
    for record, text in zip(records, texts, strict=True):
        words = text.split(" ")
        assert words and all(words) and len(text) == len(record["text"])
        n = len(words)
        pairs = comb(n, 2)
        if audit:
            exact = sum(w == u for j, w in enumerate(words) for u in words[:j])
            distinct = sum(len(w) == len(u) and sum(a != b for a, b in zip(w, u)) == 1
                           for j, w in enumerate(words) for u in words[:j])
        else:
            counts = Counter(words)
            exact = sum(comb(count, 2) for count in counts.values())
            types = sorted(counts)
            distinct = sum(counts[w]*counts[u] for j, w in enumerate(types) for u in types[:j]
                           if len(w) == len(u) and sum(a != b for a, b in zip(w, u)) == 1)
        adjacent_pairs = adjacent_exact = 0
        if previous_page == record["page"]:
            adjacent_pairs = len(previous)*n
            if audit:
                adjacent_exact = sum(a == b for a in previous for b in words)
            else:
                left, right = Counter(previous), Counter(words)
                adjacent_exact = sum(count*right[word] for word, count in left.items())
        current = (1, n, sum(w not in stock for w in words), pairs, exact, distinct,
                   adjacent_pairs, adjacent_exact)
        totals = [a+b for a, b in zip(totals, current, strict=True)]
        previous, previous_page = words, record["page"]
    return totals


def rates(counts):
    records, words, unfamiliar, pairs, exact, distinct, adjacent, adjacent_exact = counts
    assert records and words and min(counts) >= 0 and exact+distinct <= pairs and unfamiliar <= words
    return [words/records, unfamiliar/words, exact/pairs if pairs else 0.,
            distinct/pairs if pairs else 0., adjacent_exact/adjacent if adjacent else 0.]


def estimate(values, seed, margin, audit=False):
    array = np.array([values[group] for group in sorted(values)])
    assert len(array) >= 2 and np.isfinite(array).all()
    mean = fsum(array)/len(array)
    deletions = [(fsum(array)-value)/(len(array)-1) for value in array]
    indices = np.random.Generator(np.random.PCG64(seed)).integers(0, len(array), size=(2000, len(array)))
    draws = [fsum(array[row])/len(array) for row in indices] if audit else array[indices].mean(axis=1)
    low, high = map(float, np.quantile(draws, (.025, .975)))
    positive = mean > margin+GUARD and min(deletions) > margin+GUARD and low > GUARD
    negative = mean < -margin-GUARD and max(deletions) < -margin-GUARD and high < -GUARD
    equivalent = low > -margin+GUARD and high < margin-GUARD and min(deletions) > -margin+GUARD and max(deletions) < margin-GUARD
    status = "POSITIVE" if positive else "NEGATIVE" if negative else "EQUIVALENT" if equivalent else "OPEN"
    return dict(status=status, mean=mean, range=[low, high], deletion=[min(deletions), max(deletions)],
                guard=GUARD, margin=margin)


def assess(book, view_index, audit=False):
    forecasts = {}
    for pi, panel in enumerate(("FULL", "UNFAMILIAR", "FAMILIAR")):
        cells = {group: value[panel] for group, value in book.items() if value[panel]["n"]}
        records = sum(value["records"] for value in book.values())
        n = sum(value["n"] for value in cells.values())
        passes = len(cells) >= 20 and (records >= 200 if panel == "FULL" else n >= 150)
        tests = {}
        for ci, (name, plus, minus) in enumerate(CONTRASTS):
            values = {group: (value["sums"][plus]-value["sums"][minus])/value["n"] for group, value in cells.items()}
            tests[name] = estimate(values, 2211000+100000*view_index+100*pi+ci,
                                   .005 if panel == "FULL" else .02, audit) if passes else dict(status="UNASSESSABLE")
        forecasts[panel] = dict(support=dict(n=n, records=records, groups=len(cells), passes=passes), tests=tests)
    actual = np.mean([rates(row["observed"]) for row in book.values()], axis=0)
    generated = {}
    for name in model.MODELS:
        draws = np.array([np.mean([rates(row["generation"][name][j]["moments"]) for row in book.values()], axis=0)
                          for j in range(DRAWS)])
        tests = {}
        for k, (metric, margin) in enumerate(zip(METRICS, MARGINS, strict=True)):
            mean = float(draws[:, k].mean())
            low, high = float(draws[:, k].min()), float(draws[:, k].max())
            tests[metric] = dict(actual=float(actual[k]), mean=mean, range=[low, high], margin=margin,
                                 passes=bool(low <= actual[k] <= high and abs(mean-actual[k]) <= margin))
        generated[name] = dict(joint=all(value["passes"] for value in tests.values()), tests=tests)
    return dict(forecasts=forecasts, generation=generated)


def predictive_pass(panel):
    forecasts = panel["forecasts"]
    if not all(forecasts[name]["support"]["passes"] for name in ("FULL", "UNFAMILIAR")):
        return False
    if not all(forecasts["FULL"]["tests"][name]["status"] == "POSITIVE" for name in ("TWO_ROW", "TWO_FRAGMENT", "TWO_WORD")):
        return False
    if forecasts["UNFAMILIAR"]["tests"]["TWO_ROW"]["status"] != "POSITIVE":
        return False
    versus_fragment = forecasts["UNFAMILIAR"]["tests"]["TWO_FRAGMENT"]
    return min(versus_fragment["mean"], versus_fragment["range"][0], versus_fragment["deletion"][0]) > -.02+GUARD


def verdict(views):
    panels = [value["assessment"] for value in views.values()]
    if not all(panel["forecasts"][name]["support"]["passes"] for panel in panels for name in ("FULL", "UNFAMILIAR")):
        return "UNASSESSABLE_TWO_SCALE_SUPPORT"
    adequate = [name for name in model.MODELS if all(panel["generation"][name]["joint"] for panel in panels)]
    predictive = all(predictive_pass(panel) for panel in panels)
    if predictive:
        return "TWO_SCALE_JOINT_PREDICTIVE" if "TWO_SCALE" in adequate else "TWO_SCALE_PREDICTIVE_ONLY"
    if not adequate:
        return "NO_TESTED_JOINT_GENERATOR"
    if "TWO_SCALE" not in adequate:
        return "SINGLE_SCALE_ADEQUACY_WITH_OPEN_PREDICTION"
    return "OPEN_OR_MIXED"


def group_record(records, record_indices, law, lengths, stock, parameters, weights,
                 seed, out, generation_key, audit, budget):
    panels = {name: dict(n=0, sums=[0.]*4) for name in ("FULL", "UNFAMILIAR", "FAMILIAR")}
    words = []
    rows = memory = None
    page = None
    for index, record in zip(record_indices, records, strict=True):
        if page != record["page"]:
            rows, memory = model.PageRows(law, audit), model.Memory()
            page = record["page"]
        cases = model.record_cases(record, rows, memory)
        for wi, case in enumerate(cases):
            components, _ = model.word_components(case["word"], case["q"], case["pool"], case["counts"],
                                                 ALPHABET, parameters, audit)
            width = lengths.log_probability(len(case["word"]), case["remaining"])
            scores = [(width+model.log_mixture(components, weights[name]["weights"]))/model.LN2 for name in model.MODELS]
            unfamiliar = case["word"] not in stock
            panel = "UNFAMILIAR" if unfamiliar else "FAMILIAR"
            panels[panel]["n"] += 1
            for mi, score in enumerate(scores):
                panels[panel]["sums"][mi] += score
                panels["FULL"]["sums"][mi] += score
            words.append([index, wi, unfamiliar, scores])
        panels["FULL"]["n"] += len(record["text"])
        budget()
    generation = {}
    sidecar = {}
    for mi, name in enumerate(model.MODELS):
        generation[name] = []
        sidecar[name] = []
        for draw in range(DRAWS):
            rng = Random(seed+100*mi+draw)
            page = None
            texts = []
            for record in records:
                if page != record["page"]:
                    learned, bank = model.PageRows(law, audit), model.Memory()
                    page = record["page"]
                texts.append(model.draw_record(len(record["text"]), learned, bank, lengths, parameters,
                                               weights[name]["weights"], rng))
            count = moments(records, texts, stock, audit)
            text = "\n".join(texts)
            generation[name].append(dict(sha256=digest(text), moments=count))
            sidecar[name].append(text)
            budget()
    phase = "auditor" if audit else "producer"
    relative = out+"/generation/"+phase+"/"+generation_key+".json.gz"
    assert len(files.encode(sidecar)) < 8*1024**2
    write(relative, sidecar, True)
    return dict(records=len(records), record_indices=record_indices, words=words, **panels,
                observed=moments(records, [r["text"] for r in records], stock, audit),
                seed=seed, generation_key=generation_key, generation_sha256=digest(sidecar),
                generation=generation)


def evaluate(archive, split, folds, out, audit, owned, budget, checkpoint):
    frames = projected(archive, split, folds, owned)
    views, tables = {}, {}
    for vi, view in enumerate(VIEWS):
        records = frames[view]
        groups = sorted({r["group"] for r in records})
        book, fits, tables[view] = {}, {}, {}
        for held in range(5):
            law, lengths, stock, parameters, weights, info, tables[view][str(held)] = fitted(records, held, audit, budget)
            fits[str(held)] = info
            checkpoint(dict(stage="FIT_COMPLETE", view=view, fold=held))
            for gi, group in enumerate(groups):
                indices = [i for i, record in enumerate(records) if record["group"] == group and record["fold"] == held]
                if not indices:
                    continue
                members = [records[index] for index in indices]
                book[group] = group_record(members, indices, law, lengths, stock, parameters, weights,
                                          221100000+1000000*vi+10000*gi, out, view+"/"+group, audit, budget)
                checkpoint(dict(stage="GROUP_COMPLETE", view=view, group=group))
        book = dict(sorted(book.items()))
        views[view] = dict(frames=records, fits=fits, ledger=book, assessment=assess(book, vi, audit))
    return dict(outcome=verdict(views), views=views, source_policy_counts=archive["source_policy_counts"],
                protected_access=False, source_role="DERIVED_E2210_ALL_TRAIN_FRAMES",
                N_and_layout_supplied=True, original_MS_first_words_omitted=True,
                first_characters_word_widths_counts_predicted=True,
                formatting_guaranteed_by_finite_width_process=True), tables


def compare(first, second, path="root", maximum=None):
    if maximum is None:
        maximum = [0., ""]
    if isinstance(first, dict):
        assert isinstance(second, dict) and first.keys() == second.keys(), path
        for key in first:
            compare(first[key], second[key], path+"."+str(key), maximum)
    elif isinstance(first, list):
        assert isinstance(second, list) and len(first) == len(second), path
        for index, (left, right) in enumerate(zip(first, second, strict=True)):
            compare(left, right, path+"."+str(index), maximum)
    elif isinstance(first, float):
        assert np.isfinite(first) and np.isfinite(second), path
        delta = abs(first-second)
        if delta > maximum[0]:
            maximum[:] = [delta, path]
        assert delta < 1e-8, (path, first, second)
    else:
        assert type(first) == type(second) and first == second, (path, first, second)
    return maximum


def run_once(path, expected, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak = time.monotonic(), 0
    if audit:
        production = load(out+"/producer_complete.json")
        assert production["freeze_commit"] == freeze and production["status"] == "COMPLETE"
        assert production["sources_consumed"] == [path]
        assert all(files.digest(ROOT/p) == h for p, h in production["outputs"].items())
        assert not (ROOT/out/"producer_original_failure.json").exists()
    write(out+"/"+phase+"_started.json", dict(freeze_commit=freeze, owned=owned))
    consumed = []
    def budget():
        nonlocal peak
        peak = max(peak, files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-start < HARD_SECONDS, "time or memory cap"
    try:
        with (ROOT/out/(phase+"_progress.jsonl")).open("xb") as progress:
            def checkpoint(value):
                progress.write(files.encode(value))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()
            write(out+"/"+phase+"_source_journal.json", dict(path=path, sha256=expected,
                  role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2210_ALL_TRAIN_FRAMES"))
            consumed.append(path)
            result, tables = evaluate(read_archive(path, expected), split, folds, out, audit, owned, budget, checkpoint)
        budget()
        assert len(files.encode(result)) < 12*1024**2 and len(files.encode(tables)) < 8*1024**2
        output = out+("/auditor_candidate.json.gz" if audit else "/producer.json.gz")
        table_path = out+"/"+phase+"_model_tables.json.gz"
        write(output, result, True)
        write(table_path, tables, True)
        receipt = dict(status="CANDIDATE_UNVERIFIED" if audit else "COMPLETE", outcome=result["outcome"],
                       freeze_commit=freeze, sources_consumed=consumed, seconds=time.monotonic()-start,
                       peak_working_set_bytes=peak, outputs={output: files.digest(ROOT/output), table_path: files.digest(ROOT/table_path)})
        receipt["outputs"].update({p.relative_to(ROOT).as_posix(): files.digest(p)
                                   for p in (ROOT/out/"generation"/phase).rglob("*.json.gz")})
        if audit:
            write(out+"/auditor_candidate.json", receipt)
            production = load(out+"/producer_complete.json")
            assert production["freeze_commit"] == freeze and production["status"] == "COMPLETE"
            assert production["sources_consumed"] == consumed
            assert all(files.digest(ROOT/p) == h for p, h in production["outputs"].items())
            maximum = compare(read_archive(out+"/producer.json.gz", production["outputs"][out+"/producer.json.gz"]), read_archive(output, receipt["outputs"][output]))
            maximum = compare(read_archive(out+"/producer_model_tables.json.gz", production["outputs"][out+"/producer_model_tables.json.gz"]), read_archive(table_path, receipt["outputs"][table_path]), "tables", maximum)
            receipt.update(status="AUDIT_PASS", maximum_audit_delta=maximum)
        package = sum(p.stat().st_size for p in (ROOT/out).rglob("*") if p.is_file())
        assert package < 256*1024**2
        budget()
        write(out+"/"+phase+"_complete.json", receipt)
        return receipt
    except BaseException as error:
        write(out+"/"+phase+"_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
              consumed=consumed, seconds=time.monotonic()-start, peak_working_set_bytes=peak,
              remaining_passes_retired=True))
        raise


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    write(out+"/started.json", dict(source_payload_reads=0, protected_payload_reads=0))
    assert load(OUT+"/preparation/qualification.json")["status"] == "PASS"
    assert files.digest(ROOT/OWNED_SOURCE) == OWNED_SHA
    path = out+"/invented_prior_result.json.gz"
    shutil.copyfile(ROOT/OWNED_SOURCE, ROOT/path)
    split, folds = layout(True)
    write(out+"/invented_layout.json", dict(split=split, folds=folds))
    producer = run_once(path, OWNED_SHA, split, folds, out, False, "0"*40, True)
    auditor = run_once(path, OWNED_SHA, split, folds, out, True, "0"*40, True)
    write(out+"/qualification.json", dict(status="PASS", producer=producer, auditor=auditor,
          source_payload_reads=0, protected_payload_reads=0))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    registration = load(REG)
    assert registration["source"] == SOURCE and not set(SOURCE) & set(registration["bindings"])
    assert all(files.digest(ROOT/p) == h for p, h in registration["bindings"].items())
    assert load(registration["qualification"])["status"] == "PASS"
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, CODE, PROTOCOL):
        assert sha256(subprocess.check_output(["git", "show", freeze+":"+path], cwd=ROOT)).hexdigest() == files.digest(ROOT/path)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT/OUT/(phase+"_started.json")).exists()
    path, expected = next(iter(SOURCE.items()))
    split, folds = layout()
    print(json.dumps(run_once(path, expected, split, folds, OUT, audit, freeze)))


if __name__ == "__main__":
    main()
