"""Independent forward word masses and complete conditional-extent reconstruction."""
from collections import Counter
from math import exp, fsum, log
from pathlib import Path
from types import SimpleNamespace
import json
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2212 as run
from tools.E2206_independent import Law
from tools.E2211_verify import scalar_mix

G = 26
SPACE = 26


def extent_tables(counts, records):
    """Independent word-count convolution and triangular expectation solve."""
    cap = run.model.MAX_EXTENT
    rho = (records+1)/(sum(counts.values())+2)
    width = np.array([0.]+[(counts[length]+2.0**(-length))/(sum(counts.values())+1)
                          for length in range(1, cap+1)])
    partition, moment = np.zeros(cap+1), np.zeros(cap+1)
    coefficients = width.copy()
    for words in range(1, (cap+1)//2+1):
        factor = rho*(1-rho)**(words-1)
        piece = factor*coefficients[:cap-words+2]
        partition[words-1:] += piece
        moment[words-1:] += words*piece
        coefficients = np.convolve(coefficients, width)[:cap+1]
    matrix = np.eye(cap)
    for remaining in range(1, cap+1):
        denominator = fsum(width[length] for length in (*range(1, remaining-1), remaining))
        for after in range(1, remaining-1):
            length = remaining-after-1
            matrix[remaining-1, after-1] -= width[length]/denominator
    expected = np.linalg.solve(matrix, np.ones(cap))
    assert np.max(np.abs(matrix@expected-1)) < 1e-10
    return rho, width, partition, moment, np.concatenate(([0.], expected))


def width_log(length, remaining, stopped, rho, width, partition):
    if stopped:
        numerator = rho*width[length] if length == remaining else (1-rho)*width[length]*partition[remaining-length-1]
        return log(float(numerator))-log(float(partition[remaining]))
    denominator = fsum(width[n] for n in (*range(1, remaining-1), remaining))
    return log(float(width[length]))-log(denominator)


def forward_word_mass(snapshot, initial, length):
    """Propagate all two-sign histories forward before the mandatory EOS."""
    state = np.zeros(snapshot.shape[:2])
    state[initial] = 1.
    scale = 0.
    for _ in range(length):
        following = np.zeros_like(state)
        following[:, :G] = np.einsum("ab,abc->bc", state, snapshot[:, :, :G])
        total = float(following.sum())
        assert total > 0
        state = following/total
        scale += log(total)
    return scale+log(float(np.sum(state*snapshot[:, :, SPACE])))


def scalar_group(records, indices, prior, stock, rho, width, partition, mixture):
    panels = {name: dict(n=0, sums=[0.]*3) for name in ("FULL", "UNFAMILIAR", "FAMILIAR")}
    words_out = []
    decomposition = [0., 0.]
    page = None
    for index, record in zip(indices, records, strict=True):
        if page != record["page"]:
            counts = np.zeros_like(prior, dtype=np.int64)
            tape, word_history = [], []
            page = record["page"]
        a = b = len(run.ALPHABET)
        remaining = len(record["text"])
        words = record["text"].split(" ")
        for wi, word in enumerate(words):
            cutoff = max(0, len(tape)-512)
            bank = Counter(value for value, begin in word_history if begin >= cutoff and len(value) == len(word))
            snapshot = (20*prior+counts)/(20+counts.sum(axis=2, keepdims=True))
            initial = a, b
            raw, erased = [], []
            sequence = [a, b]
            for char in word:
                c = run.ALPHABET.index(char)
                raw.append(log(float(snapshot[a, b, c])))
                erased.append(log(float(snapshot[a, b, c]))-log(float(snapshot[a, b, :G].sum())))
                sequence.append(c)
                a, b = b, c
            stopped = fsum(raw)+log(float(snapshot[a, b, SPACE]))-forward_word_mass(snapshot, initial, len(word))
            erased_log = fsum(erased)
            copied = stopped if not bank else log(bank[word]/sum(bank.values())) if bank[word] else -np.inf
            mixed = scalar_mix((stopped, stopped, copied), mixture["weights"])
            local = width_log(len(word), remaining, False, rho, width, partition)
            exact = width_log(len(word), remaining, True, rho, width, partition)
            scores = [(erased_log+local)/log(2), (stopped+exact)/log(2), (mixed+exact)/log(2)]
            parts = [(exact-local)/log(2), (stopped-erased_log)/log(2)]
            assert abs(scores[1]-scores[0]-fsum(parts)) < 1e-9
            unfamiliar = word not in stock
            category = "UNFAMILIAR" if unfamiliar else "FAMILIAR"
            panels[category]["n"] += 1
            for mi, score in enumerate(scores):
                panels[category]["sums"][mi] += score
                panels["FULL"]["sums"][mi] += score
            for k, part in enumerate(parts):
                decomposition[k] += part
            words_out.append([index, wi, unfamiliar, scores, parts])
            # Update all counts once the word is complete, including its virtual EOS.
            sequence.append(SPACE)
            aa, bb, cc = np.array(sequence[:-2]), np.array(sequence[1:-1]), np.array(sequence[2:])
            np.add.at(counts, (aa, bb, cc), 1)
            a, b = sequence[-2:]
            begin = len(tape)
            tape.extend(word)
            word_history.append((word, begin))
            separator = wi+1 < len(words)
            if separator:
                tape.append(" ")
            remaining -= len(word)+separator
        assert remaining == 0
        panels["FULL"]["n"] += len(record["text"])
    return panels, words_out, decomposition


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
            assert journal["role"] == "DERIVED_E2211_ALL_TRAIN_FRAMES"
            assert run.SOURCE == {journal["path"]: journal["sha256"]}
        receipts.append(receipt)
    assert receipts[0]["freeze_commit"] == receipts[1]["freeze_commit"]
    def output(path, phase_index):
        return run.read_archive(path, receipts[phase_index]["outputs"][path])
    result = output(directory+"/producer.json.gz", 0)
    run.compare(result, output(directory+"/auditor_candidate.json.gz", 1))
    tables = output(directory+"/producer_model_tables.json.gz", 0)
    run.compare(tables, output(directory+"/auditor_model_tables.json.gz", 1))
    assert result["source_role"] == "DERIVED_E2211_ALL_TRAIN_FRAMES"
    assert result["input_container_role"] == "DERIVED_E2210_ALL_TRAIN_FRAMES"
    for flag in ("N_and_layout_supplied", "original_MS_first_words_omitted",
                 "first_characters_word_widths_counts_predicted", "raw_frames_preserved",
                 "virtual_record_final_EOS_model_events", "word_frozen_page_rows",
                 "formatting_guaranteed_by_finite_width_process"):
        assert result[flag] is True
    if owned:
        metadata = run.load(directory+"/invented_layout.json")
        split, folds = metadata["split"], metadata["folds"]
    else:
        split, folds = run.layout()
    run.projected(dict(result, source_role="DERIVED_E2210_ALL_TRAIN_FRAMES"), split, folds, owned)
    nrecords = nwords = ntables = objectives = cohorts = replays = 0
    summaries = {}
    for vi, view in enumerate(run.VIEWS):
        data = result["views"][view]
        frames = data["frames"]
        fitted = {}
        for held in range(5):
            fitting = [r for r in frames if r["fold"] not in (held, (held+1)%5)]
            reserved_indices = [i for i, r in enumerate(frames) if r["fold"] == (held+1)%5]
            reserved = [frames[i] for i in reserved_indices]
            targets = [r for r in frames if r["fold"] == held]
            texts = [r["text"]+" " for r in fitting]
            law = Law(texts, run.ALPHABET)
            prior = np.array([[law.row(a, b) for b in range(law.start+1)] for a in range(law.start+1)])
            stock = {word for r in fitting for word in r["text"].split(" ")}
            counts = Counter(len(word) for r in fitting for word in r["text"].split(" "))
            rho, width, partition, moment, local_expected = extent_tables(counts, len(fitting))
            table = tables[view][str(held)]
            assert np.max(np.abs(prior-np.array(table["spelling"]))) < 1e-12
            assert np.max(np.abs(partition[1:]/np.array(table["partition"])[1:]-1)) < 1e-10
            assert np.max(np.abs(moment[1:]/np.array(table["count_moment"])[1:]-1)) < 1e-10
            assert np.max(np.abs(local_expected-np.array(table["local_expected"]))) < 1e-10
            assert table["rho"] == rho and table["fitting_records"] == len(fitting)
            assert table["widths"] == [[length, value] for length, value in sorted(counts.items())]
            assert table["stock"] == sorted(stock)
            info = data["fits"][str(held)]
            for role, records in (("train", fitting), ("calibration", reserved), ("held", targets)):
                assert info[role] == sorted({r["group"] for r in records})
            assert info["fitting_sha256"] == run.digest(fitting) and info["calibration_sha256"] == run.digest(reserved)
            assert info["model_training_sha256"] == run.digest(texts) and info["stock_sha256"] == run.digest(sorted(stock))
            assert info["original_literal_symbols"] == sum(len(r["text"]) for r in fitting)
            assert info["added_record_final_EOS_events"] == len(fitting)
            assert info["model_symbols"] == law.symbols == info["original_literal_symbols"]+len(fitting)
            assert info["rho"] == rho and info["active_mixture_components"] == ["STOPPED", "COMPLETE_WORD"]
            sizes = Counter()
            for record in reserved:
                sizes[record["group"]] += len(record["text"])
            assert info["calibration_group_symbols"] == dict(sizes)
            fit = info["mixture"]
            assert fit["weights"][1] == 0 and min(fit["weights"][0], fit["weights"][2]) > 0
            assert abs(fsum(fit["weights"])-1) < 1e-12 and len(fit["trace"]) == 13
            assert fit["trace"][0]["weights"] == [.5, .5]
            assert all(b["objective"] >= a["objective"]-1e-7 for a, b in zip(fit["trace"], fit["trace"][1:]))
            _, cal_words, _ = scalar_group(reserved, reserved_indices, prior, stock, rho, width, partition, fit)
            terms = []
            for index, wi, _, scores, _ in cal_words:
                record = frames[index]
                values = record["text"].split(" ")
                remaining = len(record["text"])-sum(len(word)+1 for word in values[:wi])
                width_score = width_log(len(values[wi]), remaining, True, rho, width, partition)
                terms.append(1000/sizes[record["group"]]*(scores[2]*log(2)-width_score))
            objective = fsum(terms)+log(fit["weights"][0])+log(fit["weights"][2])
            run.compare(fit["trace"][-1]["objective"], objective)
            objectives += 1
            simple = SimpleNamespace(alphabet=run.ALPHABET, index={c: i for i, c in enumerate(run.ALPHABET)},
                                     start=len(run.ALPHABET), p=prior)
            fitted[held] = prior, simple, stock, rho, width, partition, moment, local_expected, counts
            ntables += 1
        rebuilt = {}
        for group, saved in data["ledger"].items():
            indices = [i for i, r in enumerate(frames) if r["group"] == group]
            assert indices == saved["record_indices"]
            members = [frames[i] for i in indices]
            held = members[0]["fold"]
            prior, simple, stock, rho, width, partition, moment, local_expected, counts = fitted[held]
            fit = data["fits"][str(held)]["mixture"]
            panels, word_rows, parts = scalar_group(members, indices, prior, stock, rho, width, partition, fit)
            run.compare(saved["words"], word_rows)
            run.compare(saved["decomposition"], parts)
            for name, value in panels.items():
                run.compare(saved[name], value)
            expected = [fsum(local_expected[len(r["text"])] for r in members),
                        fsum(moment[len(r["text"])]/partition[len(r["text"])] for r in members)]
            run.compare(saved["conditional_expected_words"], expected)
            run.compare(saved["observed"], run.base.moments(members, [r["text"] for r in members], stock, True))
            path = directory+"/generation/producer/"+saved["generation_key"]+".json.gz"
            sidecar = output(path, 0)
            assert run.digest(sidecar) == saved["generation_sha256"]
            assert sidecar == output(directory+"/generation/auditor/"+saved["generation_key"]+".json.gz", 1)
            for mi, name in enumerate(run.MODELS):
                assert len(sidecar[name]) == run.DRAWS
                for j, text in enumerate(sidecar[name]):
                    strings = text.split("\n")
                    assert run.digest(text) == saved["generation"][name][j]["sha256"]
                    run.compare(saved["generation"][name][j]["moments"], run.base.moments(members, strings, stock, True))
                    cohorts += 1
                replay, _ = run.draw_group(members, simple, run.model.ExtentLaw(counts, tables[view][str(held)]["fitting_records"]),
                                           stock, fit, saved["seed"], mi, 0, True, lambda: None)
                assert "\n".join(replay) == sidecar[name][0]
                replays += 1
            group_result = dict(saved)
            group_result.update(panels)
            group_result.update(words=word_rows, decomposition=parts, conditional_expected_words=expected)
            rebuilt[group] = group_result
            nrecords += len(members)
            nwords += len(word_rows)
        assessment = run.assess(rebuilt, vi, True)
        run.compare(data["assessment"], assessment)
        summaries[view] = dict(assessment=assessment)
    assert result["outcome"] == run.verdict(summaries)
    main_bytes, table_bytes = len(run.files.encode(result)), len(run.files.encode(tables))
    package = sum(path.stat().st_size for path in (ROOT/directory).rglob("*") if path.is_file())
    assert main_bytes < 12*1024**2 and table_bytes < 8*1024**2 and package < 256*1024**2
    proof = dict(status="PASS", outcome=result["outcome"], independent_records=nrecords, independent_words=nwords,
                 independent_tables=ntables, independent_calibration_objectives=objectives,
                 complete_generated_group_cohorts=cohorts, exact_preselected_group_replays=replays,
                 renewal_partitions_rebuilt_by_word_count_convolution=True,
                 local_count_expectations_rebuilt_by_linear_solve=True, word_masses_rebuilt_forward=True,
                 main_uncompressed_bytes=main_bytes, tables_uncompressed_bytes=table_bytes,
                 package_bytes=package, seconds=time.monotonic()-start,
                 actual_corpus_payload_reads=0, protected_payload_reads=0, assessment=summaries, receipts=receipts)
    run.write(directory+"/independent_verification.json", proof)
    print(json.dumps({key: value for key, value in proof.items() if key not in ("assessment", "receipts")}))


if __name__ == "__main__":
    directory = sys.argv[1] if len(sys.argv) > 1 else run.OUT
    verify(directory, "/owned/" in directory)
