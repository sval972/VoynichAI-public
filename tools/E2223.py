"""Compare global and within-width vocabulary correction at supplied literal N."""
from hashlib import sha256
from math import log
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2222 as previous
from tools import coupled_extent_study as study

base, core, schema = previous.base, previous.core, previous.schema
files, write, load, read_archive = previous.files, previous.write, previous.load, previous.read_archive
SOURCE = {"results/E2222/producer.json.gz":
          "509cd425ccebcddc3446cd3d232fad0b4a5a7ca0572dcbe913d00249e2281c66"}
OWNED_SOURCE = "results/E2222/owned/1795143567377267300/producer.json.gz"
OWNED_SHA = "cc40c7402bb983065fd654b3fdbaf85bd486e2f4a2add33909357ad50fc1e28c"
OWNED_LAYOUT = "results/E2222/owned/1795143567377267300/invented_layout.json"
TABLE_SHA = previous.previous.previous.previous.TABLE_SHA
OWNED_TABLE_SHA = previous.previous.previous.previous.OWNED_TABLE_SHA
OUT, REG = "results/E2223", "data/metadata/E2223_registration.json"
CODE = "tools/E2223.py"
PROTOCOL = "experiments/E2223_COUPLED_EXTENT_PROTOCOL.md"
MODELS, VIEWS = study.model.MODELS, previous.VIEWS
CONTRASTS = (("JOINT_CONDITIONAL_ENDO", 0, 1), ("JOINT_CONDITIONAL_RENEWAL", 0, 2))
HARD_SECONDS = 10800


def score_panels(words, records):
    panels = {name:dict(n=0, sums=[0., 0., 0.])
              for name in ("FULL", "UNFAMILIAR", "FAMILIAR")}
    for word in words:
        selected = "UNFAMILIAR" if word["unknown"] else "FAMILIAR"
        panels[selected]["n"] += 1
        for index, value in enumerate(word["scores"]):
            panels[selected]["sums"][index] += value
            panels["FULL"]["sums"][index] += value
    panels["FULL"]["n"] = sum(len(row["text"]) for row in records)
    return panels


def group_record(records, indices, saved, prior, widths, stock, compiled,
                 joint_offset, conditional_offset, seed, out, key, audit,
                 cohorts, budget, checkpoint):
    assert saved["record_indices"] == indices
    words = study.trace(records, prior, widths, stock, compiled,
                        joint_offset, conditional_offset, audit, budget)
    maximum = [0., ""]
    for row, old in zip(words, saved["words"], strict=True):
        assert (row["locus"], row["position"], row["unknown"]) == (
            old["locus"], old["position"], old["unknown"])
        maximum = base.compare(row["conditional_spelling_bits"], old["scores"][0],
                               row["locus"], maximum)
    observed = base.moments(records, [row["text"] for row in records], stock, audit)
    assert observed == saved["observed"]
    generation, strings = {}, {}
    for mi, kind in enumerate(MODELS):
        generation[kind], strings[kind] = [], []
        offset = joint_offset if kind == "JOINT" else conditional_offset
        for draw in range(cohorts):
            generated = study.draw(records, prior, widths, stock, compiled, kind, offset,
                                   seed+100*mi+draw, audit, budget)
            texts = generated.pop("texts")
            text = "\n".join(texts)
            moments = base.moments(records, texts, stock, audit)
            assert moments[0] == observed[0]
            assert moments[1] == generated["generated_words"]
            assert moments[2] == generated["generated_unfamiliar"]
            generation[kind].append(dict(generated, moments=moments, sha256=base.digest(text)))
            strings[kind].append(text)
            checkpoint(dict(stage="COHORT_COMPLETE", key=key, model=kind, draw=draw))
    assert len(files.encode(strings)) < 8*1024**2
    phase = "auditor" if audit else "producer"
    write(out+"/generation/"+phase+"/"+key+".json.gz", strings, True)
    return dict(records=len(records), record_indices=indices, words=words,
        **score_panels(words, records), observed=observed, generation=generation,
        seed=seed, generation_key=key, generation_sha256=base.digest(strings),
        maximum_original_conditional_score_delta=maximum[0], supplied_N_integrity=True)


def assess(book, view_index, audit=False, cohorts=19):
    support = dict(records=sum(row["records"] for row in book.values()), groups=len(book),
        within_pair_groups=sum(row["observed"][3] > 0 for row in book.values()),
        adjacent_pair_groups=sum(row["observed"][6] > 0 for row in book.values()))
    support["passes"] = (min(support["groups"], support["within_pair_groups"],
                            support["adjacent_pair_groups"]) >= 20 and support["records"] >= 200)
    forecasts = {}
    for pi, panel in enumerate(("FULL", "UNFAMILIAR", "FAMILIAR")):
        cells = {group:row[panel] for group, row in book.items() if row[panel]["n"]}
        count = sum(row["n"] for row in cells.values())
        passes = len(cells) >= 20 and (support["records"] >= 200 if panel == "FULL" else count >= 150)
        tests = {}
        for ci, (name, plus, minus) in enumerate(CONTRASTS):
            values = {group:(row["sums"][plus]-row["sums"][minus])/row["n"]
                      for group, row in cells.items()}
            tests[name] = (base.estimate(values, 2223100+100000*view_index+100*pi+ci,
                                        .005 if panel == "FULL" else .02, audit)
                           if passes else dict(status="UNASSESSABLE"))
        forecasts[panel] = dict(n=count, groups=len(cells), passes=passes, tests=tests)
    actual = np.mean([base.rates(row["observed"]) for row in book.values()], axis=0)
    generation = {}
    for name in MODELS:
        draws = np.array([np.mean([base.rates(row["generation"][name][draw]["moments"])
                                   for row in book.values()], axis=0) for draw in range(cohorts)])
        tests = {}
        for index, (metric, margin) in enumerate(zip(base.METRICS, base.MARGINS, strict=True)):
            mean = float(draws[:, index].mean())
            low, high = float(draws[:, index].min()), float(draws[:, index].max())
            tests[metric] = dict(actual=float(actual[index]), mean=mean, range=[low, high],
                margin=margin, passes=bool(low <= actual[index] <= high and abs(mean-actual[index]) <= margin))
        generation[name] = dict(tests=tests, joint=all(cell["passes"] for cell in tests.values()))
    return dict(support=support, forecasts=forecasts, generation=generation)


def verdict(views):
    panels = [view["assessment"] for view in views.values()]
    if not all(panel["support"]["passes"] and panel["forecasts"]["FULL"]["passes"] for panel in panels):
        return "UNASSESSABLE_COUPLED_EXTENT"
    statuses = [panel["forecasts"]["FULL"]["tests"][name]["status"]
                for panel in panels for name, _, _ in CONTRASTS]
    if all(status == "POSITIVE" for status in statuses):
        return "GLOBAL_COUPLING_FORECAST_ADVANTAGE"
    if all(status == "NEGATIVE" for status in statuses):
        return "CONDITIONAL_WIDTH_FORECAST_ADVANTAGE"
    if all(status == "EQUIVALENT" for status in statuses):
        return "COUPLED_FORECASTS_WITHIN_MARGIN"
    return "OPEN_OR_MIXED_COUPLED_FORECASTS"


def evaluate(archive, split, folds, out, audit, owned, budget, checkpoint):
    frames = study.projected(archive, split, folds, owned)
    cohorts = 3 if owned else 19
    views, tables = {}, {}
    for vi, view in enumerate(VIEWS):
        components, tables[view] = core.reconstruct(frames[view], audit)
        fitted = {}
        for held, (prior, widths, stock) in components.items():
            info = archive["views"][view]["base_fits"][str(held)]
            fitting = [row for row in frames[view] if row["fold"] not in (held, (held+1)%5)]
            assert info["model_training_sha256"] == base.digest([row["text"]+" " for row in fitting])
            assert info["stock_sha256"] == base.digest(sorted(stock))
            conditional = archive["views"][view]["calibration_fits"][str(held)]
            assert conditional["status"] == "FINITE_OFFSET" and conditional["support"]["passes"]
            compiled = study.model.fixed.compile_stock(stock, prior.alphabet)
            reserved = [row for row in frames[view] if row["fold"] == (held+1)%5]
            fit = study.reserve_offset(reserved, prior, widths, stock, compiled, audit, budget)
            # The old fit also contains its original trace, which the new global fit does not copy.
            assert abs(fit["conditional_offset_identity_check"]["offset"]-conditional["offset"]) < 1e-8
            fitted[held] = fit, compiled, conditional["offset"]
            checkpoint(dict(stage="GLOBAL_FIT_COMPLETE", view=view, fold=held))
        valid = all(entry[0]["status"] == "FINITE_OFFSET" and entry[0]["support"]["passes"]
                    for entry in fitted.values())
        book = {}
        if valid:
            for gi, group in enumerate(sorted({row["group"] for row in frames[view]})):
                indices = [i for i, row in enumerate(frames[view]) if row["group"] == group]
                records = [frames[view][i] for i in indices]
                held = records[0]["fold"]
                prior, widths, stock = components[held]
                fit, compiled, conditional = fitted[held]
                info = archive["views"][view]["base_fits"][str(held)]
                assert group in info["held"] and group not in info["train"]+info["calibration"]
                book[group] = group_record(records, indices, archive["views"][view]["ledger"][group],
                    prior, widths, stock, compiled, fit["offset"], conditional,
                    222300000+1000000*vi+10000*gi, out, view+"/"+group, audit,
                    cohorts, budget, checkpoint)
                checkpoint(dict(stage="GROUP_COMPLETE", view=view, group=group))
        views[view] = dict(frames=frames[view], base_fits=archive["views"][view]["base_fits"],
            calibration_fits=archive["views"][view]["calibration_fits"],
            global_fits={str(held):entry[0] for held, entry in fitted.items()}, ledger=book,
            assessment=assess(book, vi, audit, cohorts) if valid else
                       dict(support=dict(passes=False)))
    table_sha = sha256(gzip.compress(files.encode(tables), mtime=0)).hexdigest()
    assert table_sha == (OWNED_TABLE_SHA if owned else TABLE_SHA)
    adequate = [name for name in MODELS if all(data["assessment"].get("generation", {}).get(
        name, {}).get("joint", False) for data in views.values())]
    return dict(outcome=verdict(views), adequate_laws=adequate,
        adequacy_outcome="JOINT_ADEQUACY" if adequate else "NO_TESTED_JOINT_GENERATOR",
        views=views, source_role="DERIVED_E2222_ALL_TRAIN_FRAMES",
        input_container_role=archive["source_role"], source_policy_counts=archive["source_policy_counts"],
        protected_access=False, raw_frames_preserved=True, original_MS_first_words_omitted=True,
        N_and_layout_supplied=True, counts_widths_spaces_and_signs_predicted=True,
        original_table_reconstruction_sha256=table_sha, original_table_body_reads=0,
        original_generation_sidecar_body_reads=0, base_model_parameter_changes=0,
        conditional_offset_changes=0, fitting_vocabulary_additions=0, query_refits=0,
        new_global_parameters=10, cohorts_per_model=cohorts, qualification_owned=owned,
        word_frozen_page_rows=True, virtual_record_final_EOS_model_events=True,
        supplied_width_reference_scores_used_only_for_identity=True,
        shared_class_mass_required=False, query_word_donor_cache=False), tables


def run_once(path, expected, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    assert not (ROOT/out/(phase+"_started.json")).exists()
    start, peak = time.monotonic(), 0
    write(out+"/"+phase+"_started.json", dict(freeze_commit=freeze, owned=owned))
    write(out+"/"+phase+"_source_journal.json", dict(path=path, sha256=expected,
        role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2222_ALL_TRAIN_FRAMES"))
    def budget():
        nonlocal peak
        peak = max(peak, files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-start < HARD_SECONDS, "time or memory cap"
    try:
        with (ROOT/out/(phase+"_progress.jsonl")).open("xb") as stream:
            def checkpoint(value):
                stream.write(files.encode(value))
                stream.flush()
                assert stream.tell() < 5*1024**2
                budget()
            result, tables = evaluate(read_archive(path, expected), split, folds, out,
                                      audit, owned, budget, checkpoint)
        assert len(files.encode(result)) < 24*1024**2 and len(files.encode(tables)) < 8*1024**2
        output = out+("/auditor_candidate.json.gz" if audit else "/producer.json.gz")
        table_path = out+"/"+phase+"_model_tables.json.gz"
        write(output, result, True)
        write(table_path, tables, True)
        outputs = {name:files.digest(ROOT/name) for name in (output, table_path)}
        outputs.update({p.relative_to(ROOT).as_posix():files.digest(p)
                        for p in (ROOT/out/"generation"/phase).rglob("*.json.gz")})
        receipt = dict(status="CANDIDATE_UNVERIFIED" if audit else "COMPLETE",
            outcome=result["outcome"], freeze_commit=freeze, outputs=outputs, sources_consumed=[path],
            seconds=time.monotonic()-start, peak_working_set_bytes=peak)
        if audit:
            write(out+"/auditor_candidate.json", receipt)
            production = load(out+"/producer_complete.json")
            assert production["status"] == "COMPLETE" and production["freeze_commit"] == freeze
            assert all(files.digest(ROOT/name) == digest for name, digest in production["outputs"].items())
            maximum = base.compare(read_archive(out+"/producer.json.gz",
                production["outputs"][out+"/producer.json.gz"]), result)
            maximum = base.compare(read_archive(out+"/producer_model_tables.json.gz",
                production["outputs"][out+"/producer_model_tables.json.gz"]), tables, "tables", maximum)
            receipt.update(status="AUDIT_PASS", maximum_audit_delta=maximum)
        assert sum(p.stat().st_size for p in (ROOT/out).rglob("*") if p.is_file()) < 128*1024**2
        budget()
        receipt.update(seconds=time.monotonic()-start, peak_working_set_bytes=peak)
        write(out+"/"+phase+"_complete.json", receipt)
        return receipt
    except BaseException as error:
        import traceback
        write(out+"/"+phase+"_original_failure.json", dict(type=type(error).__name__, error=str(error),
            traceback=traceback.format_exc(), sources_consumed=[path],
            seconds=time.monotonic()-start, peak_working_set_bytes=peak))
        raise


def main():
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    registration = load(REG)
    assert registration["source"] == SOURCE and not set(SOURCE)&set(registration["bindings"])
    assert all(files.digest(ROOT/path) == expected for path, expected in registration["bindings"].items())
    assert load(registration["qualification"])["status"] == "PASS"
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, CODE, PROTOCOL):
        assert sha256(subprocess.check_output(["git", "show", freeze+":"+path], cwd=ROOT)).hexdigest() == files.digest(ROOT/path)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    audit = "--audit" in sys.argv
    if audit:
        receipt = load(OUT+"/producer_complete.json")
        assert receipt["status"] == "COMPLETE" and receipt["freeze_commit"] == freeze
        assert all(files.digest(ROOT/path) == expected for path, expected in receipt["outputs"].items())
    split, folds = schema.markers.aligned.edit.coverage.setup.layout_metadata()
    path, expected = next(iter(SOURCE.items()))
    print(json.dumps(run_once(path, expected, split, folds, OUT, audit, freeze)))


if __name__ == "__main__":
    main()
