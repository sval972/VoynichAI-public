"""Rebuild crossed forecasts, priors and generated evidence from new outputs."""
from collections import Counter
from math import fsum, log
from pathlib import Path
from types import SimpleNamespace
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2215 as run
from tools.E2212_verify import extent_tables, forward_word_mass, width_log
from tools.E2206_independent import Law

base = run.base


def scalar_forecasts(records, indices, prior, stock, rho, width, partition):
    panels = {name: dict(n=0, sums=[0., 0.]) for name in ("FULL", "UNFAMILIAR", "FAMILIAR")}
    output = []
    page = None
    for index, record in zip(indices, records, strict=True):
        if record["page"] != page:
            counts = np.zeros_like(prior, dtype=np.int64)
            page = record["page"]
        a = b = len(run.reference.ALPHABET)
        remaining = len(record["text"])
        for wi, word in enumerate(record["text"].split(" ")):
            snapshot = (20*prior+counts)/(20+counts.sum(axis=2, keepdims=True))
            initial = a, b
            raw, erased = [], []
            path = [a, b]
            for char in word:
                c = run.reference.ALPHABET.index(char)
                value = float(snapshot[a, b, c])
                raw.append(log(value))
                erased.append(log(value)-log(float(snapshot[a, b, :26].sum())))
                path.append(c)
                a, b = b, c
            stopped = fsum(raw)+log(float(snapshot[a, b, 26]))-forward_word_mass(snapshot, initial, len(word))
            local = width_log(len(word), remaining, False, rho, width, partition)
            renewal = width_log(len(word), remaining, True, rho, width, partition)
            scores = [(stopped+local)/log(2), (fsum(erased)+renewal)/log(2)]
            unfamiliar = word not in stock
            category = "UNFAMILIAR" if unfamiliar else "FAMILIAR"
            panels[category]["n"] += 1
            for mi, score in enumerate(scores):
                panels[category]["sums"][mi] += score
                panels["FULL"]["sums"][mi] += score
            output.append([index, wi, unfamiliar, scores])
            path.append(26)
            np.add.at(counts, (path[:-2], path[1:-1], path[2:]), 1)
            a, b = b, 26
            remaining -= len(word)+(len(word) < remaining)
        assert remaining == 0
    panels["FULL"]["n"] = sum(len(row["text"]) for row in records)
    return panels, output


def verify(directory, owned=False):
    start = time.monotonic()
    receipts = []
    for phase in ("producer", "auditor"):
        receipt = run.load(directory+"/"+phase+"_complete.json")
        assert receipt["status"] == ("COMPLETE" if phase == "producer" else "AUDIT_PASS")
        assert all(run.files.digest(ROOT/path) == expected for path, expected in receipt["outputs"].items())
        journal = run.load(directory+"/"+phase+"_source_journal.json")
        assert receipt["sources_consumed"] == [journal["path"]]
        assert 0 < receipt["seconds"] < 900 and receipt["peak_working_set_bytes"] < 768*1024**2
        assert journal["sha256"] == (run.OWNED_SHA if owned else next(iter(run.SOURCE.values())))
        assert journal["role"] == ("OWNED_INVENTED_DERIVED" if owned else "DERIVED_E2212_ALL_TRAIN_FRAMES")
        receipts.append(receipt)
    assert receipts[0]["freeze_commit"] == receipts[1]["freeze_commit"]
    def output(path, phase=0):
        return run.read_archive(path, receipts[phase]["outputs"][path])
    result = output(directory+"/producer.json.gz")
    base.compare(result, output(directory+"/auditor_candidate.json.gz", 1))
    tables = output(directory+"/producer_model_tables.json.gz")
    base.compare(tables, output(directory+"/auditor_model_tables.json.gz", 1))
    expected_table = run.OWNED_TABLE_SHA if owned else run.TABLE_SHA
    assert run.files.digest(ROOT/directory/"producer_model_tables.json.gz") == expected_table
    assert result["original_table_reconstruction_sha256"] == expected_table
    assert result["source_role"] == "DERIVED_E2212_ALL_TRAIN_FRAMES"
    assert result["input_container_role"] == "DERIVED_E2211_ALL_TRAIN_FRAMES"
    assert result["protected_access"] is False and result["original_table_body_reads"] == 0
    if owned:
        layout = run.load(directory+"/invented_layout.json")
        split, folds = layout["split"], layout["folds"]
    else:
        split, folds = run.schema.markers.aligned.edit.coverage.setup.layout_metadata()
    run.schema.projected(result, split, folds, owned)
    ntables = nrecords = nwords = cohorts = replays = couplings = 0
    summaries = {}
    for vi, view in enumerate(run.VIEWS):
        data = result["views"][view]
        frames = data["frames"]
        laws = {}
        for held in range(5):
            fitting = [row for row in frames if row["fold"] not in (held, (held+1)%5)]
            texts = [row["text"]+" " for row in fitting]
            counted = Law(texts, run.reference.ALPHABET)
            prior = np.array([[counted.row(a, b) for b in range(counted.start+1)]
                              for a in range(counted.start+1)])
            stock = {word for row in fitting for word in row["text"].split(" ")}
            counts = Counter(len(word) for row in fitting for word in row["text"].split(" "))
            rho, width, partition, moment, local = extent_tables(counts, len(fitting))
            table = tables[view][str(held)]
            assert np.max(np.abs(prior-np.array(table["spelling"]))) < 1e-12
            assert np.max(np.abs(partition[1:]/np.array(table["partition"])[1:]-1)) < 1e-10
            assert np.max(np.abs(moment[1:]/np.array(table["count_moment"])[1:]-1)) < 1e-10
            assert np.max(np.abs(local-np.array(table["local_expected"]))) < 1e-10
            assert table["stock"] == sorted(stock) and table["rho"] == rho
            assert table["widths"] == [[length, count] for length, count in sorted(counts.items())]
            info = data["fits"][str(held)]
            assert info["model_training_sha256"] == base.digest(texts)
            assert info["stock_sha256"] == base.digest(sorted(stock))
            simple = SimpleNamespace(alphabet=run.reference.ALPHABET,
                                     index={char: i for i, char in enumerate(run.reference.ALPHABET)},
                                     start=len(run.reference.ALPHABET), p=prior)
            laws[held] = prior, simple, stock, rho, width, partition, counts, len(fitting)
            ntables += 1
        rebuilt = {}
        for group, saved in data["ledger"].items():
            indices = [index for index, row in enumerate(frames) if row["group"] == group]
            assert saved["record_indices"] == indices
            records = [frames[index] for index in indices]
            prior, simple, stock, rho, width, partition, counts, fitting_records = laws[records[0]["fold"]]
            panels, words = scalar_forecasts(records, indices, prior, stock, rho, width, partition)
            base.compare(saved["words"], words)
            inherited_panels, inherited_words = run.combine_forecasts(saved["inherited_word_forecasts"], records, indices, stock)
            base.compare(words, inherited_words)
            for name in panels:
                base.compare(saved[name], panels[name])
                base.compare(inherited_panels[name], panels[name])
            observed = base.moments(records, [row["text"] for row in records], stock, True)
            assert saved["observed"] == observed
            sidecar_path = directory+"/generation/producer/"+saved["generation_key"]+".json.gz"
            sidecar = output(sidecar_path)
            assert base.digest(sidecar) == saved["generation_sha256"]
            assert sidecar == output(directory+"/generation/auditor/"+saved["generation_key"]+".json.gz", 1)
            for mi, name in enumerate(run.MODELS):
                assert len(sidecar[name]) == 19
                for draw, text in enumerate(sidecar[name]):
                    assert base.digest(text) == saved["generation"][name][draw]["sha256"]
                    moments = base.moments(records, text.split("\n"), stock, True)
                    assert saved["generation"][name][draw]["moments"] == moments
                    assert moments[:2] == saved["inherited_generation"][run.DIAGONALS[mi]][draw]["moments"][:2]
                    cohorts += 1
                    couplings += 1
                widths = run.core.model.ExtentLaw(counts, fitting_records)
                texts = run.core.draw(records, simple, widths, mi == 0, mi == 1,
                                      saved["seed"]+100*mi, True)
                assert "\n".join(texts) == sidecar[name][0]
                replays += 1
            group_rebuilt = dict(saved)
            group_rebuilt.update(panels)
            group_rebuilt.update(words=words, observed=observed)
            rebuilt[group] = group_rebuilt
            nrecords += len(records)
            nwords += len(words)
        assessment = run.assess(rebuilt, vi, True)
        base.compare(data["assessment"], assessment)
        summaries[view] = dict(assessment=assessment)
    assert result["outcome"] == run.verdict(summaries)
    adequate = [name for name in run.MODELS
                if all(data["assessment"]["generation"][name]["joint"] for data in summaries.values())]
    assert adequate == result["adequate_laws"]
    assert result["adequacy_outcome"] == ("JOINT_ADEQUACY" if adequate else "NO_TESTED_JOINT_GENERATOR")
    main_bytes = len(run.files.encode(result))
    table_bytes = len(run.files.encode(tables))
    package = sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert main_bytes < 12*1024**2 and table_bytes < 8*1024**2 and package < 256*1024**2
    proof = dict(status="PASS", outcome=result["outcome"], adequacy_outcome=result["adequacy_outcome"],
                 independent_records=nrecords, independent_words=nwords, independent_tables=ntables,
                 complete_generated_group_cohorts=cohorts, exact_preselected_group_replays=replays,
                 inherited_count_couplings_verified=couplings, word_masses_rebuilt_forward=True,
                 renewal_partitions_rebuilt_by_word_count_convolution=True,
                 original_input_archive_reads=0, original_table_body_reads=0, protected_payload_reads=0,
                 new_derived_TRAIN_text_reconstructed=True, main_uncompressed_bytes=main_bytes,
                 tables_uncompressed_bytes=table_bytes, package_bytes=package,
                 seconds=time.monotonic()-start, assessment=summaries, receipts=receipts)
    run.write(directory+"/independent_verification.json", proof)
    print({key: value for key, value in proof.items() if key not in ("assessment", "receipts")})


if __name__ == "__main__":
    verify(sys.argv[1], "/owned/" in sys.argv[1])
