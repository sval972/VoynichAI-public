"""Attribute fresh-law vocabulary error through fixed crossed components."""
from collections import defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import shutil
import subprocess
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import crossed_stopping_extent as core
from tools import E2200 as schema
from tools.E2212_verify import scalar_group

reference = core.reference
base = reference.base
files, write, load, read_archive = reference.files, reference.write, reference.load, reference.read_archive
SOURCE = {"results/E2212/producer.json.gz": "e8b4ee7da577f972f0761959a5d627210d2852e009e359bca799e4edca89e4ca"}
TABLE_SHA = "213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2"
OWNED_SOURCE = "results/E2212/owned/1795093999039453900/producer.json.gz"
OWNED_SHA = "ee7fc8a6078ede2563dad6975228894553d93e106a7ebd31348d183bc6b68d09"
OWNED_TABLE_SHA = "e22d2273293467cb64c33140bdaba2015cc94564d717188fe3d7fcc6f680dcf7"
OWNED_LAYOUT = "results/E2212/owned/1795093999039453900/invented_layout.json"
OUT = "results/E2215"
REG = "data/metadata/E2215_registration.json"
CODE = "tools/E2215.py"
PROTOCOL = "experiments/E2215_CROSSED_COMPONENT_PROTOCOL.md"
MODELS = ("END_ONLY", "EXTENT_ONLY")
DIAGONALS = ("ERASED", "STOPPED")
VIEWS = reference.VIEWS


def projected(archive, split, folds, owned):
    assert archive["source_role"] == "DERIVED_E2211_ALL_TRAIN_FRAMES"
    assert archive["protected_access"] is False
    for key in ("raw_frames_preserved", "N_and_layout_supplied", "original_MS_first_words_omitted",
                "word_frozen_page_rows", "virtual_record_final_EOS_model_events"):
        assert archive[key] is True
    frames = schema.projected(archive, split, folds, owned)
    assert all(1 <= len(row["text"]) <= core.model.MAX_EXTENT
               for records in frames.values() for row in records)
    return frames


def combine_forecasts(words, records, indices, stock):
    lookup = {(index, offset): word for index, record in zip(indices, records, strict=True)
              for offset, word in enumerate(record["text"].split(" "))}
    panels = {name: dict(n=0, sums=[0., 0.]) for name in ("FULL", "UNFAMILIAR", "FAMILIAR")}
    output = []
    for index, offset, unfamiliar, old_scores, parts in words:
        word = lookup.pop((index, offset))
        assert unfamiliar == (word not in stock)
        assert len(old_scores) == 3 and len(parts) == 2
        assert abs(old_scores[1]-old_scores[0]-fsum(parts)) < 1e-9
        scores = [old_scores[0]+parts[1], old_scores[0]+parts[0]]
        category = "UNFAMILIAR" if unfamiliar else "FAMILIAR"
        panels[category]["n"] += 1
        for mi, score in enumerate(scores):
            panels[category]["sums"][mi] += score
            panels["FULL"]["sums"][mi] += score
        output.append([index, offset, unfamiliar, scores])
    assert not lookup
    panels["FULL"]["n"] = sum(len(row["text"]) for row in records)
    return panels, output


def group_record(records, indices, archived, prior, widths, stock, mixture, seed,
                 out, key, audit, budget, checkpoint):
    assert archived["record_indices"] == indices and archived["seed"] == seed
    original_words = archived["words"]
    if audit:
        _, rebuilt_words, _ = scalar_group(records, indices, prior.p, stock, widths.rho,
                                          widths.width, widths.partition, mixture)
        base.compare(original_words, rebuilt_words)
        original_words = rebuilt_words
    panels, words = combine_forecasts(original_words, records, indices, stock)
    observed = base.moments(records, [record["text"] for record in records], stock, audit)
    assert observed == archived["observed"]
    generated, sidecar = {}, {}
    for mi, name in enumerate(MODELS):
        spelling, extent = mi == 0, mi == 1
        generated[name], sidecar[name] = [], []
        for draw in range(19):
            texts = core.draw(records, prior, widths, spelling, extent,
                              seed+100*int(extent)+draw, audit)
            moments = base.moments(records, texts, stock, audit)
            original = archived["generation"][DIAGONALS[mi]][draw]["moments"]
            assert moments[:2] == original[:2], "Original count/width coupling failed"
            text = "\n".join(texts)
            generated[name].append(dict(sha256=base.digest(text), moments=moments))
            sidecar[name].append(text)
            checkpoint(dict(stage="CROSSED_DRAW_COMPLETE", key=key, model=name, draw=draw))
            budget()
    phase = "auditor" if audit else "producer"
    path = out+"/generation/"+phase+"/"+key+".json.gz"
    assert len(files.encode(sidecar)) < 8*1024**2
    write(path, sidecar, True)
    return dict(records=len(records), record_indices=indices, words=words, **panels,
                observed=observed, generation=generated, seed=seed, generation_key=key,
                generation_sha256=base.digest(sidecar),
                inherited_word_forecasts=archived["words"],
                inherited_generation={name: archived["generation"][name] for name in DIAGONALS})


def assess(book, view_index, audit=False):
    support = dict(records=sum(row["records"] for row in book.values()), groups=len(book))
    support["passes"] = support["records"] >= 200 and support["groups"] >= 20
    values, summaries = {}, {}
    for group, row in book.items():
        actual = base.rates(row["observed"])[1]
        means = [fsum(base.rates(cell["moments"])[1] for cell in row["generation"][name])/19
                 for name in MODELS]
        errors = [abs(mean-actual) for mean in means]
        values[group] = errors[1]-errors[0]
        diagonals = [fsum(base.rates(cell["moments"])[1] for cell in row["inherited_generation"][name])/19
                     for name in DIAGONALS]
        effects = dict(END_AT_LOCAL=means[0]-diagonals[0],
                       END_AT_RENEWAL=diagonals[1]-means[1],
                       EXTENT_AT_ERASED=means[1]-diagonals[0],
                       EXTENT_AT_STOPPED=diagonals[1]-means[0],
                       INTERACTION=diagonals[1]-means[0]-means[1]+diagonals[0])
        assert abs(effects["END_AT_RENEWAL"]-effects["END_AT_LOCAL"]-effects["INTERACTION"]) < 1e-12
        summaries[group] = dict(actual=actual, means=means, errors=errors, difference=values[group],
                                inherited_diagonal_means=diagonals, conditional_effects=effects)
    primary = base.estimate(values, 2215000+100000*view_index, .02, audit) if support["passes"] else dict(status="UNASSESSABLE")
    actual = np.mean([base.rates(row["observed"]) for row in book.values()], axis=0)
    generation = {}
    for name in MODELS:
        draws = np.array([np.mean([base.rates(row["generation"][name][draw]["moments"])
                                  for row in book.values()], axis=0) for draw in range(19)])
        tests = {}
        for k, (metric, margin) in enumerate(zip(base.METRICS, base.MARGINS, strict=True)):
            mean = float(draws[:, k].mean())
            low, high = float(draws[:, k].min()), float(draws[:, k].max())
            tests[metric] = dict(actual=float(actual[k]), mean=mean, range=[low, high],
                                 margin=margin, passes=bool(low <= actual[k] <= high and abs(mean-actual[k]) <= margin))
        generation[name] = dict(joint=all(value["passes"] for value in tests.values()), tests=tests)
    forecasts = {}
    for pi, panel in enumerate(("FULL", "UNFAMILIAR", "FAMILIAR")):
        cells = {group: row[panel] for group, row in book.items() if row[panel]["n"]}
        n = sum(row["n"] for row in cells.values())
        eligible = len(cells) >= 20 and (support["records"] >= 200 if panel == "FULL" else n >= 150)
        difference = {group: (row["sums"][0]-row["sums"][1])/row["n"] for group, row in cells.items()}
        forecasts[panel] = dict(n=n, groups=len(cells), passes=eligible,
            inherited_factor_contrast=base.estimate(difference, 2215500+100000*view_index+pi,
                                                    .005 if panel == "FULL" else .02, audit)
            if eligible else dict(status="UNASSESSABLE"))
    diagnostics = {}
    for label in ("END_AT_LOCAL", "END_AT_RENEWAL", "EXTENT_AT_ERASED", "EXTENT_AT_STOPPED", "INTERACTION"):
        numbers = [value["conditional_effects"][label] for value in summaries.values()]
        diagnostics[label] = dict(mean=fsum(numbers)/len(numbers), group_range=[min(numbers), max(numbers)])
    return dict(support=support, primary=primary, group_errors=summaries,
                generation=generation, inherited_forecast_diagnostics=forecasts,
                conditional_effect_diagnostics=diagnostics)


def verdict(views):
    panels = [value["assessment"] for value in views.values()]
    if not all(panel["support"]["passes"] for panel in panels):
        return "UNASSESSABLE_COMPONENT_ERROR"
    statuses = [panel["primary"]["status"] for panel in panels]
    if statuses == ["POSITIVE"]*2:
        return "ENDING_COMPONENT_SMALLER_ERROR"
    if statuses == ["NEGATIVE"]*2:
        return "EXTENT_COMPONENT_SMALLER_ERROR"
    if statuses == ["EQUIVALENT"]*2:
        return "COMPONENT_ERRORS_WITHIN_MARGIN"
    return "OPEN_OR_MIXED_COMPONENT_ERRORS"


def evaluate(archive, split, folds, out, audit, owned, budget, checkpoint):
    frames = projected(archive, split, folds, owned)
    views, tables, all_components = {}, {}, {}
    for view in VIEWS:
        all_components[view], tables[view] = core.reconstruct(frames[view], audit)
        checkpoint(dict(stage="TABLES_RECONSTRUCTED", view=view))
    table_sha = sha256(gzip.compress(files.encode(tables), mtime=0)).hexdigest()
    assert table_sha == (OWNED_TABLE_SHA if owned else TABLE_SHA), "Original table identity mismatch"
    for vi, view in enumerate(VIEWS):
        records = frames[view]
        components = all_components[view]
        groups = sorted({record["group"] for record in records})
        book = {}
        for gi, group in enumerate(groups):
            indices = [index for index, row in enumerate(records) if row["group"] == group]
            members = [records[index] for index in indices]
            held = members[0]["fold"]
            prior, widths, stock = components[held]
            fitting = [row for row in records if row["fold"] not in (held, (held+1)%5)]
            info = archive["views"][view]["fits"][str(held)]
            assert info["model_training_sha256"] == base.digest([row["text"]+" " for row in fitting])
            assert info["stock_sha256"] == base.digest(sorted(stock))
            assert group in info["held"] and group not in info["train"]
            seed = 221200000+1000000*vi+10000*gi
            book[group] = group_record(members, indices, archive["views"][view]["ledger"][group],
                                       prior, widths, stock, info["mixture"], seed,
                                       out, view+"/"+group, audit, budget, checkpoint)
            checkpoint(dict(stage="CROSSED_GROUP_COMPLETE", view=view, group=group))
        book = dict(sorted(book.items()))
        assessment = assess(book, vi, audit)
        old_assessment = archive["views"][view]["assessment"]
        for name, diagonal in zip(MODELS, DIAGONALS, strict=True):
            assert assessment["generation"][name]["tests"]["WORDS_PER_RECORD"] == old_assessment["generation"][diagonal]["tests"]["WORDS_PER_RECORD"]
        views[view] = dict(frames=records, fits=archive["views"][view]["fits"], ledger=book, assessment=assessment)
    adequate = [name for name in MODELS
                if all(data["assessment"]["generation"][name]["joint"] for data in views.values())]
    result = dict(outcome=verdict(views), views=views, adequate_laws=adequate,
                  adequacy_outcome="JOINT_ADEQUACY" if adequate else "NO_TESTED_JOINT_GENERATOR",
                  source_role="DERIVED_E2212_ALL_TRAIN_FRAMES", input_container_role=archive["source_role"],
                  source_policy_counts=archive["source_policy_counts"], protected_access=False,
                  original_table_reconstruction_sha256=table_sha, original_table_body_reads=0,
                  N_and_layout_supplied=True, original_MS_first_words_omitted=True,
                  raw_frames_preserved=True, word_frozen_page_rows=True,
                  virtual_record_final_EOS_model_events=True,
                  primary_conditioned_on_fitted_models_and_nineteen_generated_draws=True,
                  inherited_scores_and_diagonal_generation_explicit=True)
    budget()
    return result, tables


def run_once(path, expected, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak = time.monotonic(), 0
    write(out+"/"+phase+"_started.json", dict(freeze_commit=freeze, owned=owned))
    write(out+"/"+phase+"_source_journal.json", dict(path=path, sha256=expected,
          role="OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2212_ALL_TRAIN_FRAMES"))
    def budget():
        nonlocal peak
        peak = max(peak, files.working_set())
        assert peak < 768*1024**2 and time.monotonic()-start < 900, "time or memory cap"
    try:
        with (ROOT/out/(phase+"_progress.jsonl")).open("xb") as stream:
            def checkpoint(value):
                stream.write(files.encode(value))
                stream.flush()
                assert stream.tell() < 1024**2
                budget()
            result, tables = evaluate(read_archive(path, expected), split, folds, out, audit, owned, budget, checkpoint)
        assert len(files.encode(result)) < 12*1024**2 and len(files.encode(tables)) < 8*1024**2
        output = out+("/auditor_candidate.json.gz" if audit else "/producer.json.gz")
        table_path = out+"/"+phase+"_model_tables.json.gz"
        write(output, result, True)
        write(table_path, tables, True)
        outputs = {output: files.digest(ROOT/output), table_path: files.digest(ROOT/table_path)}
        outputs.update({p.relative_to(ROOT).as_posix(): files.digest(p)
                        for p in (ROOT/out/"generation"/phase).rglob("*.json.gz")})
        receipt = dict(status="CANDIDATE_UNVERIFIED" if audit else "COMPLETE", outcome=result["outcome"], freeze_commit=freeze,
                       sources_consumed=[path], seconds=time.monotonic()-start,
                       peak_working_set_bytes=peak, outputs=outputs)
        if audit:
            write(out+"/auditor_candidate.json", receipt)
            production = load(out+"/producer_complete.json")
            assert production["freeze_commit"] == freeze and production["status"] == "COMPLETE"
            assert all(files.digest(ROOT/p) == h for p, h in production["outputs"].items())
            maximum = base.compare(read_archive(out+"/producer.json.gz", production["outputs"][out+"/producer.json.gz"]), result)
            maximum = base.compare(read_archive(out+"/producer_model_tables.json.gz", production["outputs"][out+"/producer_model_tables.json.gz"]), tables, "tables", maximum)
            receipt.update(status="AUDIT_PASS", maximum_audit_delta=maximum)
        assert sum(p.stat().st_size for p in (ROOT/out).rglob("*") if p.is_file()) < 256*1024**2
        budget()
        receipt.update(seconds=time.monotonic()-start, peak_working_set_bytes=peak)
        write(out+"/"+phase+"_complete.json", receipt)
        return receipt
    except BaseException as error:
        write(out+"/"+phase+"_original_failure.json", dict(
            type=type(error).__name__, error=str(error), sources_consumed=[path],
            seconds=time.monotonic()-start, peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    write(out+"/started.json", dict(actual_payload_reads=0, protected_payload_reads=0))
    assert load(OUT+"/preparation/final/qualification.json")["status"] == "PASS"
    path = out+"/invented_prior_result.json.gz"
    shutil.copyfile(ROOT/OWNED_SOURCE, ROOT/path)
    packet = load(OWNED_LAYOUT)
    write(out+"/invented_layout.json", packet)
    production = run_once(path, OWNED_SHA, packet["split"], packet["folds"], out, False, "0"*40, True)
    audited = run_once(path, OWNED_SHA, packet["split"], packet["folds"], out, True, "0"*40, True)
    write(out+"/qualification.json", dict(status="PASS", producer=production, auditor=audited,
                                        actual_payload_reads=0, protected_payload_reads=0))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    registration = load(REG)
    assert registration["source"] == SOURCE and not set(SOURCE) & set(registration["bindings"])
    assert all(files.digest(ROOT/path) == expected for path, expected in registration["bindings"].items())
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
    if audit:
        production = load(OUT+"/producer_complete.json")
        assert production["status"] == "COMPLETE" and production["freeze_commit"] == freeze
        assert all(files.digest(ROOT/path) == expected for path, expected in production["outputs"].items())
    path, expected = next(iter(SOURCE.items()))
    split, folds = schema.markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(path, expected, split, folds, OUT, audit, freeze)))


if __name__ == "__main__":
    main()
