"""Compare explicit word stopping and exact record-extent conditioning."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log
from pathlib import Path
from random import Random
import json
import shutil
import subprocess
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2211 as base
from src.statistics import stopped_extent_words as model
from tools.E2194_span import SignLaw

files, write, load, digest, read_archive, compare = base.files, base.write, base.load, base.digest, base.read_archive, base.compare
SOURCE = {"results/E2211/producer.json.gz": "5c1f8b8a522bf817d21e22188a149b108dfbcf5ef0bb94c0fb6a654d2f36a721"}
OWNED_SOURCE = "results/E2211/owned/1795089406671110100/producer.json.gz"
OWNED_SHA = "7e7fa527857cc24ad2fbf3d1b1f704231f0422bea11e916543fea81f4d3e900f"
OWNED_LAYOUT = "results/E2211/owned/1795089406671110100/invented_layout.json"
OUT = "results/E2212"
REG = "data/metadata/E2212_registration.json"
CODE = "tools/E2212.py"
PROTOCOL = "experiments/E2212_STOPPED_EXTENT_PROTOCOL.md"
VIEWS, ALPHABET, DRAWS = base.VIEWS, base.ALPHABET, base.DRAWS
HARD_SECONDS = 900
MODELS = ("ERASED", "STOPPED", "COPY")
CONTRASTS = (("STOPPED_ERASED", 1, 0), ("COPY_STOPPED", 2, 1), ("COPY_ERASED", 2, 0))
METRICS, MARGINS, GUARD = base.METRICS, base.MARGINS, base.GUARD


def layout(owned=False):
    if owned:
        packet = load(OWNED_LAYOUT)
        return packet["split"], packet["folds"]
    return base.layout()


def projected(archive, split, folds, owned=False):
    assert archive["protected_access"] is False
    assert archive["source_role"] == "DERIVED_E2210_ALL_TRAIN_FRAMES"
    # Reuse the ancestral frame schema after checking the literal input role.
    # This header adapter preserves the original archive and its source identity.
    frames = base.projected(dict(archive, source_role="DERIVED_E2208_ALL_TRAIN_FRAMES"), split, folds, owned)
    assert all(len(record["text"]) <= model.MAX_EXTENT for records in frames.values() for record in records), "MAX_EXTENT512_COMPUTATIONAL_SCOPE"
    return frames


def cases(records, prior, widths, audit=False):
    pages = defaultdict(list)
    for record in records:
        pages[record["page"]].append(record)
    result = []
    for members in pages.values():
        rows, memory = model.WordRows(prior, audit), base.model.Memory()
        for record in members:
            rows.reset_context()
            words = record["text"].split(" ")
            remaining = len(record["text"])
            for wi, word in enumerate(words):
                bank = memory.word_counts(len(word))
                erased, stopped = rows.probability_pair(word)
                total = sum(bank.values())
                copied = stopped if not total else log(bank[word]/total) if bank[word] else -np.inf
                local_width = widths.log_probability(len(word), remaining, False)
                stopped_width = widths.log_probability(len(word), remaining, True)
                result.append(dict(record=record, offset=wi, word=word, erased=erased,
                                   stopped=stopped, copied=copied,
                                   local_width=local_width, stopped_width=stopped_width))
                separator = wi+1 < len(words)
                memory.observe(word, separator)
                remaining -= len(word)+separator
            assert remaining == 0
    return result


def fitted(records, held, audit, budget):
    fitting = [r for r in records if r["fold"] not in (held, (held+1)%5)]
    reserved = [r for r in records if r["fold"] == (held+1)%5]
    targets = [r for r in records if r["fold"] == held]
    groups = [set(r["group"] for r in values) for values in (fitting, reserved, targets)]
    assert all(groups) and not any(groups[i] & groups[j] for i in range(3) for j in range(i))
    texts = [r["text"]+" " for r in fitting]
    prior = SignLaw(texts, ALPHABET, audit)
    stock = {word for r in fitting for word in r["text"].split(" ")}
    counts = Counter(len(word) for r in fitting for word in r["text"].split(" "))
    widths = model.ExtentLaw(counts, len(fitting))
    calibration = cases(reserved, prior, widths, audit)
    sizes = Counter()
    for record in reserved:
        sizes[record["group"]] += len(record["text"])
    assert len(sizes) >= 6 and sum(sizes.values()) >= 300
    weighted = [dict(weight=1000/sizes[case["record"]["group"]]) for case in calibration]
    vectors = [np.array((case["stopped"], case["stopped"], case["copied"])) for case in calibration]
    fit = base.model.fit_weights(weighted, vectors, "WORD")
    info = dict(train=sorted(groups[0]), calibration=sorted(groups[1]), held=sorted(groups[2]),
                fitting_sha256=digest(fitting), calibration_sha256=digest(reserved),
                model_training_sha256=digest(texts), stock_sha256=digest(sorted(stock)),
                original_literal_symbols=sum(len(r["text"]) for r in fitting),
                added_record_final_EOS_events=len(fitting), model_symbols=prior.count,
                calibration_group_symbols=dict(sizes), rho=widths.rho, mixture=fit,
                active_mixture_components=["STOPPED", "COMPLETE_WORD"])
    assert info["model_symbols"] == info["original_literal_symbols"]+len(fitting)
    table = dict(spelling=prior.p.tolist(), widths=[[length, count] for length, count in sorted(counts.items())],
                 stock=sorted(stock), fitting_records=len(fitting), rho=widths.rho,
                 partition=widths.partition.tolist(), count_moment=widths.count_moment.tolist(),
                 local_expected=widths.local_expected.tolist())
    budget()
    return prior, widths, stock, fit, info, table


def forecast(case, mixture):
    copied = base.model.log_mixture(np.array((case["stopped"], case["stopped"], case["copied"])), mixture["weights"])
    return [(case["erased"]+case["local_width"])/log(2),
            (case["stopped"]+case["stopped_width"])/log(2),
            (copied+case["stopped_width"])/log(2)]


def draw_group(records, prior, widths, stock, mixture, seed, model_index, draw, audit, budget):
    rng = Random(seed+100*model_index+draw)
    page = None
    texts = []
    for record in records:
        if page != record["page"]:
            rows, memory = model.WordRows(prior, audit), base.model.Memory()
            page = record["page"]
        rows.reset_context()
        remaining = len(record["text"])
        words = []
        while remaining:
            width = widths.draw(remaining, model_index != 0, rng)
            bank = memory.word_counts(width)
            copying = model_index == 2 and rng.random() < mixture["weights"][2]
            if copying and bank:
                choices = sorted(bank)
                word = rng.choices(choices, weights=[bank[w] for w in choices], k=1)[0]
                rows.observe_word(word)
            else:
                word = rows.draw_word(width, model_index != 0, rng)
            separator = width < remaining
            memory.observe(word, separator)
            words.append(word)
            remaining -= width+separator
        text = " ".join(words)
        assert len(text) == len(record["text"])
        texts.append(text)
        budget()
    return texts, base.moments(records, texts, stock, audit)


def group_record(records, indices, prior, widths, stock, mixture, seed, out, key, audit, budget):
    panels = {name: dict(n=0, sums=[0.]*3) for name in ("FULL", "UNFAMILIAR", "FAMILIAR")}
    lookup = {(record["page"], record["locus"]): index for index, record in zip(indices, records, strict=True)}
    words = []
    components = [0., 0.]
    for case in cases(records, prior, widths, audit):
        index = lookup[case["record"]["page"], case["record"]["locus"]]
        scores = forecast(case, mixture)
        unfamiliar = case["word"] not in stock
        category = "UNFAMILIAR" if unfamiliar else "FAMILIAR"
        panels[category]["n"] += 1
        for mi, value in enumerate(scores):
            panels[category]["sums"][mi] += value
            panels["FULL"]["sums"][mi] += value
        width_gain = (case["stopped_width"]-case["local_width"])/log(2)
        spelling_gain = (case["stopped"]-case["erased"])/log(2)
        assert abs(scores[1]-scores[0]-width_gain-spelling_gain) < 1e-9
        components[0] += width_gain
        components[1] += spelling_gain
        words.append([index, case["offset"], unfamiliar, scores, [width_gain, spelling_gain]])
    panels["FULL"]["n"] = sum(len(r["text"]) for r in records)
    assert abs(panels["FULL"]["sums"][1]-panels["FULL"]["sums"][0]-fsum(components)) < 1e-8
    generation, sidecar = {}, {}
    for mi, name in enumerate(MODELS):
        generation[name], sidecar[name] = [], []
        for draw in range(DRAWS):
            texts, moments = draw_group(records, prior, widths, stock, mixture, seed, mi, draw, audit, budget)
            text = "\n".join(texts)
            generation[name].append(dict(sha256=digest(text), moments=moments))
            sidecar[name].append(text)
    phase = "auditor" if audit else "producer"
    path = out+"/generation/"+phase+"/"+key+".json.gz"
    assert len(files.encode(sidecar)) < 8*1024**2
    write(path, sidecar, True)
    expected = [fsum(widths.expected_words(len(r["text"]), stopped) for r in records)
                for stopped in (False, True)]
    return dict(records=len(records), record_indices=indices, words=words, **panels,
                decomposition=components, conditional_expected_words=expected,
                observed=base.moments(records, [r["text"] for r in records], stock, audit),
                seed=seed, generation_key=key, generation_sha256=digest(sidecar), generation=generation)


def assess(book, vi, audit=False):
    forecasts = {}
    for pi, panel in enumerate(("FULL", "UNFAMILIAR", "FAMILIAR")):
        cells = {g: row[panel] for g, row in book.items() if row[panel]["n"]}
        records = sum(row["records"] for row in book.values())
        n = sum(row["n"] for row in cells.values())
        passes = len(cells) >= 20 and (records >= 200 if panel == "FULL" else n >= 150)
        tests = {}
        for ci, (name, plus, minus) in enumerate(CONTRASTS):
            values = {g: (row["sums"][plus]-row["sums"][minus])/row["n"] for g, row in cells.items()}
            tests[name] = base.estimate(values, 2212000+100000*vi+100*pi+ci,
                                       .005 if panel == "FULL" else .02, audit) if passes else dict(status="UNASSESSABLE")
        forecasts[panel] = dict(support=dict(n=n, records=records, groups=len(cells), passes=passes), tests=tests)
    generated = {}
    actual = np.mean([base.rates(row["observed"]) for row in book.values()], axis=0)
    for name in MODELS:
        draws = np.array([np.mean([base.rates(row["generation"][name][j]["moments"]) for row in book.values()], axis=0)
                          for j in range(DRAWS)])
        tests = {}
        for k, (metric, margin) in enumerate(zip(METRICS, MARGINS, strict=True)):
            mean = float(draws[:, k].mean())
            low, high = float(draws[:, k].min()), float(draws[:, k].max())
            tests[metric] = dict(actual=float(actual[k]), mean=mean, range=[low, high], margin=margin,
                                 passes=bool(low <= actual[k] <= high and abs(mean-actual[k]) <= margin))
        generated[name] = dict(joint=all(value["passes"] for value in tests.values()), tests=tests)
    diagnostics = {}
    if forecasts["FULL"]["support"]["passes"]:
        for k, label in enumerate(("WIDTH", "SPELLING")):
            values = {g: row["decomposition"][k]/row["FULL"]["n"] for g, row in book.items()}
            diagnostics[label] = base.estimate(values, 2212900+100000*vi+k, .005, audit)
        for k, label in enumerate(("LOCAL_WIDTH", "RENEWAL")):
            values = {g: (row["conditional_expected_words"][k]-row["observed"][1])/row["records"] for g, row in book.items()}
            diagnostics[label+"_EXPECTED_COUNT_GAP"] = base.estimate(values, 2212950+100000*vi+k, .2, audit)
    return dict(forecasts=forecasts, generation=generated, diagnostics=diagnostics)


def verdict(views):
    panels = [value["assessment"] for value in views.values()]
    if not all(panel["forecasts"][name]["support"]["passes"] for panel in panels for name in ("FULL", "UNFAMILIAR")):
        return "UNASSESSABLE_STOPPED_EXTENT_SUPPORT"
    adequate = [name for name in MODELS if all(panel["generation"][name]["joint"] for panel in panels)]
    def positive(panel, cohort, name):
        return panel["forecasts"][cohort]["tests"][name]["status"] == "POSITIVE"
    copy_preferred = "COPY" in adequate and all(
        positive(panel, "FULL", "COPY_STOPPED") and positive(panel, "FULL", "COPY_ERASED")
        and positive(panel, "UNFAMILIAR", "COPY_ERASED")
        and min(panel["forecasts"]["UNFAMILIAR"]["tests"]["COPY_STOPPED"]["mean"],
                panel["forecasts"]["UNFAMILIAR"]["tests"]["COPY_STOPPED"]["range"][0],
                panel["forecasts"]["UNFAMILIAR"]["tests"]["COPY_STOPPED"]["deletion"][0]) > -.02+GUARD
        for panel in panels)
    stopped_preferred = "STOPPED" in adequate and all(
        positive(panel, "FULL", "STOPPED_ERASED") and positive(panel, "UNFAMILIAR", "STOPPED_ERASED")
        for panel in panels)
    if copy_preferred:
        return "COPY_JOINT_PREFERRED"
    if stopped_preferred:
        return "STOPPED_JOINT_PREFERRED"
    if not adequate:
        return "NO_TESTED_JOINT_GENERATOR"
    if adequate == ["ERASED"]:
        return "ERASED_ONLY_JOINT_ADEQUATE"
    return "JOINT_ADEQUACY_WITH_OPEN_PREFERENCE"


def evaluate(archive, split, folds, out, audit, owned, budget, checkpoint):
    frames = projected(archive, split, folds, owned)
    views, tables = {}, {}
    for vi, view in enumerate(VIEWS):
        records = frames[view]
        groups = sorted({r["group"] for r in records})
        book, fits, tables[view] = {}, {}, {}
        for held in range(5):
            prior, widths, stock, mixture, fits[str(held)], tables[view][str(held)] = fitted(records, held, audit, budget)
            checkpoint(dict(stage="FIT_COMPLETE", view=view, fold=held))
            for gi, group in enumerate(groups):
                indices = [j for j, record in enumerate(records) if record["group"] == group and record["fold"] == held]
                if indices:
                    members = [records[j] for j in indices]
                    book[group] = group_record(members, indices, prior, widths, stock, mixture,
                                               221200000+1000000*vi+10000*gi, out, view+"/"+group, audit, budget)
                    checkpoint(dict(stage="GROUP_COMPLETE", view=view, group=group))
        book = dict(sorted(book.items()))
        views[view] = dict(frames=records, fits=fits, ledger=book, assessment=assess(book, vi, audit))
    return dict(outcome=verdict(views), views=views, source_policy_counts=archive["source_policy_counts"],
                protected_access=False, source_role="DERIVED_E2211_ALL_TRAIN_FRAMES",
                input_container_role=archive["source_role"], N_and_layout_supplied=True,
                original_MS_first_words_omitted=True, first_characters_word_widths_counts_predicted=True,
                raw_frames_preserved=True, virtual_record_final_EOS_model_events=True,
                word_frozen_page_rows=True, formatting_guaranteed_by_finite_width_process=True), tables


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
                  role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2211_ALL_TRAIN_FRAMES"))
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
