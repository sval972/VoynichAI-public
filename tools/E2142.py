"""Predict an ordinary space when all cuts have the same facing two signs."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
from math import fsum, log, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2141 as previous
from src.statistics.continuous_line import ContinuousLine, render

wordfit, grouped, memory = previous.wordfit, previous.grouped, previous.memory
base, page, encode, markers = previous.base, previous.page, previous.encode, previous.markers
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
HARD_SECONDS, CAP = previous.HARD_SECONDS, previous.CAP
OUT = "results/E2142"
REG = "data/metadata/E2142_registration.json"
PROTOCOL = "experiments/E2142_SAME_FACING_ORDINARY_CUT_PROTOCOL.md"
CODE = "tools/E2142.py"
MODELS = ("FREQ", "AWARE", "DOC", "TYPED2", "WIDTH_FAMILIARITY", "CONTINUOUS", "FAIR")
PANELS = {"FULL": (100, 15), "ALL_UNFAMILIAR": (60, 12)}
CONTRASTS = {
    "DOC_OVER_WIDTH_FAMILIARITY": (2, 4),
    "DOC_OVER_FAIR": (2, 6),
    "WIDTH_FAMILIARITY_OVER_FAIR": (4, 6),
    "CONTINUOUS_OVER_DOC": (5, 2),
    "CONTINUOUS_OVER_FAIR": (5, 6),
    "DOC_OVER_TYPED2": (2, 3),
    "TYPED2_OVER_WIDTH_FAMILIARITY": (3, 4),
    "DOC_OVER_FREQ": (2, 0),
    "DOC_OVER_AWARE": (2, 1),
}
LOG2 = log(2.)


def candidate_offsets(tape, actual, audit):
    facing = tape[actual-1:actual+1]
    assert len(facing) == 2 and min(actual, len(tape)-actual) >= 2
    if audit:
        offsets = tuple(i for i in range(2, len(tape)-1)
                        if (tape[:i][-1], tape[i:][0]) == tuple(facing))
    else:
        offsets = tuple(i for i, pair in enumerate(zip(tape, tape[1:]), 1)
                        if 2 <= i <= len(tape)-2 and pair == tuple(facing))
    assert actual in offsets
    return offsets


def roster(rows, audit, budget):
    loci, groups = defaultdict(list), defaultdict(list)
    census, options = Counter(), Counter()
    for r in rows:
        loci[r["locus"]].append(r)
    for locus, line in sorted(loci.items()):
        line.sort(key=lambda r: r["i"])
        assert [r["i"] for r in line] == list(range(1, len(line)+1))
        words = [r["word"] for r in line]
        full_tape = "".join(words)
        edges = (0, *accumulate(map(len, words)))
        census["lines"] += 1
        for j, (left, right) in enumerate(zip(line, line[1:])):
            census["pairs"] += 1
            actual = len(words[j])
            if min(actual, len(words[j+1])) < 2:
                census["short"] += 1
                continue
            tape = words[j] + words[j+1]
            offsets = candidate_offsets(tape, actual, audit)
            if len(offsets) == 1:
                census["unique"] += 1
                continue
            assert left["group"] == right["group"] and left["fold"] == right["fold"]
            rest = edges[1:j+1] + edges[j+2:-1]
            assert tuple(sorted((*rest, edges[j]+actual))) == edges[1:-1]
            groups[left["group"]].append(dict(
                locus=locus, index=left["i"], fold=left["fold"], actual=actual, options=offsets,
                tape=tape, roles=(left["role"], right["role"]),
                line=full_tape, rest=rest, start=edges[j]))
            census["eligible"] += 1
            options[len(offsets)] += 1
        budget()
    assert census["pairs"] == census["short"] + census["unique"] + census["eligible"]
    return groups, dict(census=dict(census), option_counts=dict(options), groups=len(groups))


def width_familiarity(word, role, stock, meta, alphabet_size):
    width = len(word)
    known_mass = meta["known_fraction"][role][width][-1]
    known_size = meta["stock_sizes"][str(width)]
    mass, size = (known_mass, known_size) if word in stock else (
        1. - known_mass, alphabet_size**width - known_size)
    assert 0 < mass <= 1. and size > 0
    return log2(meta["common_widths"][role][width]) + log2(mass) - log2(size)


def choice_scores(alternatives, actual, audit):
    columns = tuple(zip(*alternatives, strict=True))
    if audit:
        peaks = tuple(map(max, columns))
        scores = tuple(
            alternatives[actual][i] - m - log2(fsum(2.**(x-m) for x in xs))
            for i, (m, xs) in enumerate(zip(peaks, columns, strict=True))
        )
    else:
        matrix = np.asarray(alternatives)
        scores = tuple(float(x) for x in matrix[actual] - np.logaddexp2.reduce(matrix, axis=0))
    assert len(scores) == len(MODELS)
    assert all(np.isfinite(x) and x <= 1e-9 for x in scores)
    assert abs(scores[-1] + log2(len(alternatives))) < 1e-10
    return scores


def score_group(trials, forecast, meta, stock, continuous, audit, budget):
    @lru_cache(maxsize=4000)
    def word_scores(word, role):
        word_bits = forecast(word, role)[0]
        width_bits = width_familiarity(word, role, stock, meta, len(grouped.ALPHABET))
        return (*word_bits[:4], width_bits)

    records = []
    for trial in trials:
        tape, options = trial["tape"], trial["options"]
        roles = trial["roles"]
        choices, categories = [], []
        actual_i = options.index(trial["actual"])
        for offset in options:
            words = (tape[:offset], tape[offset:])
            categories.append(tuple(w in stock for w in words))
            parts = [word_scores(w, role) for w, role in zip(words, roles, strict=True)]
            cuts = tuple(sorted((*trial["rest"], trial["start"] + offset)))
            full = render(trial["line"], cuts)
            actual_mask = trial["rest"] + (trial["start"] + trial["actual"],)
            assert len(cuts) == len(set(cuts)) == len(actual_mask)
            if audit:
                actual_line = render(trial["line"], tuple(sorted(actual_mask)))
                original = "".join(actual_line).split(" ")
                index = trial["index"] - 1
                assert full == tuple(" ".join((*original[:index], *words, *original[index+2:])))
            choices.append((*map(sum, zip(*parts, strict=True)), continuous.log_probability(full)/LOG2, 0.))
        observed = choice_scores(choices, actual_i, audit)
        records.append(dict(
            locus=trial["locus"], index=trial["index"], actual=trial["actual"],
            options=options, roles=roles, pair_width=len(tape),
            context_digest=sha256(encode([trial["line"], trial["rest"], trial["start"]])).hexdigest(),
            known=categories, all_unfamiliar=not any(any(c) for c in categories),
            scores=observed, chosen_best=[choices[actual_i][i] >= max(row[i] for row in choices) - 1e-10
                                         for i in range(len(MODELS))],
        ))
        budget()
    return records


def assess(book, panel, seed, audit):
    live = {}
    for group, records in book.items():
        subset = [r["scores"] for r in records if panel == "FULL" or r["all_unfamiliar"]]
        if subset:
            live[group] = subset
    total = sum(map(len, live.values()))
    need_n, need_g = PANELS[panel]
    ready = total >= need_n and len(live) >= need_g
    tests = {}
    for i, (label, (a, b)) in enumerate(CONTRASTS.items()):
        delta = {g: fsum(r[a]-r[b] for r in xs)/len(xs) for g, xs in live.items()}
        tests[label] = memory.infer(delta, seed+i, audit, .02) if ready else {"status": "UNASSESSABLE"}
    group_bits = {
        g: [fsum(r[i] for r in xs)/len(xs) for i in range(len(MODELS))]
        for g, xs in live.items()
    }
    return dict(support=dict(slots=total, groups=len(live), passes=ready), tests=tests,
                group_bits=group_bits)


def verdict(views):
    if not all(v["panels"]["FULL"]["support"]["passes"] for v in views.values()):
        return "UNASSESSABLE_SAME_FACING_SUPPORT"
    statuses = [v["panels"]["FULL"]["tests"] for v in views.values()]
    if all(t["DOC_OVER_WIDTH_FAMILIARITY"]["status"] == t["DOC_OVER_FAIR"]["status"]
           == "POSITIVE" for t in statuses):
        return "SPELLING_BEYOND_WIDTH_AND_FAMILIARITY"
    if all(t["DOC_OVER_WIDTH_FAMILIARITY"]["status"] in ("EQUIVALENT", "NEGATIVE")
           and t["WIDTH_FAMILIARITY_OVER_FAIR"]["status"] == "POSITIVE" for t in statuses):
        return "WIDTH_AND_FAMILIARITY_SUFFICIENT_FOR_COMPARISON"
    return "OPEN_OR_MIXED"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    material = grouped.input_rows(raw, entries, audit, budget)
    views, plans = {}, {}
    for vi, view in enumerate(VIEWS):
        rows = material[view]
        groups, info = roster(rows, audit, budget)
        if not owned:
            assert len(rows) == (5000, 12676)[vi] and info["census"]["lines"] == (682, 1575)[vi]
            assert info["census"]["pairs"] == (4318, 11101)[vi]
        assert info["census"]["lines"] == len(entries[view])
        views[view] = dict(roster=info, panels={}, ledger={}, fits={})
        plans[view] = groups
        checkpoint(dict(stage="SUPPORT_CENSUS", view=view, **info))
    supported = all(v["roster"]["census"].get("eligible", 0) >= PANELS["FULL"][0]
                    and v["roster"]["groups"] >= PANELS["FULL"][1] for v in views.values())
    for vi, view in enumerate(VIEWS):
        card, groups = views[view], plans[view]
        if supported:
            for fold in range(5):
                training = [r for r in material[view] if r["fold"] != fold]
                train_groups = {r["group"] for r in training}
                held = [g for g in sorted(groups) if folds[g] == fold]
                assert train_groups and not train_groups.intersection(held)
                if not held:
                    continue
                stock = {r["word"] for r in training}
                train_lines = wordfit.training_lines(training)
                (freq, doc), dictionary = wordfit.dictionaries.prepare(training, audit, budget)
                aware, extra = wordfit.ranked_aware(train_lines, doc, freq, audit, budget)
                forecast, _, meta = wordfit.fitted_laws(training, (freq, aware, doc), CAP, audit, budget)
                assert len(stock) == sum(meta["stock_sizes"].values())
                continuous = ContinuousLine([tuple(" ".join(ws)) for ws in train_lines], grouped.ALPHABET)
                card["fits"][str(fold)] = dict(
                    train=sorted(train_groups), held=held, train_slots=len(training),
                    train_lines=len(train_lines), dictionary=dictionary, aware=extra, word=meta,
                    continuous_sha256=sha256(encode(continuous.snapshot())).hexdigest())
                checkpoint(dict(stage="FIT_SEALED", view=view, fold=fold, held=len(held)))
                for group in held:
                    trials = groups[group]
                    assert all(r["fold"] == fold for r in trials)
                    card["ledger"][group] = score_group(trials, forecast, meta, stock, continuous, audit, budget)
                    checkpoint(dict(stage="GROUP_COMPLETE", view=view, group=group, trials=len(trials)))
            assert set(card["ledger"]) == set(groups)
        card["panels"] = {p: assess(card["ledger"], p, 2142000+1000*vi+100*j, audit)
                          for j, p in enumerate(PANELS)}
        if not supported:
            full = card["panels"]["FULL"]
            n, k = card["roster"]["census"].get("eligible", 0), card["roster"]["groups"]
            a, b = PANELS["FULL"]
            full["support"].update(slots=n, groups=k, passes=n >= a and k >= b, evaluated=False)
            card["panels"]["ALL_UNFAMILIAR"]["support"]["evaluated"] = False
    return dict(outcome=verdict(views), both_view_support=supported, models=MODELS,
                views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    for audit in (False, True):
        assert candidate_offsets("xabxabxy", 2, audit) == (2, 5)
        assert candidate_offsets("xabxabxy", 5, audit) == (2, 5)
        assert candidate_offsets("abxxx", 2, audit) == (2,)
        assert candidate_offsets("aaaaaa", 2, audit) == (2, 3, 4)
        tied = choice_scores([[0.]*7, [0.]*7, [0.]*7], 2, audit)
        assert all(abs(x + log2(3.)) < 1e-10 for x in tied)
        choices = [[1.]*6+[0.], [3.]*6+[0.]]
        scores = choice_scores(choices, 1, audit)
        assert all(abs(x-log2(.8)) < 1e-10 for x in scores[:6])
        assert scores[-1] == -1.
        meta = dict(known_fraction={"role": [None, None, (.25,)]},
                    common_widths={"role": [0., 0., 1.]}, stock_sizes={"2": 1})
        weights = [2.**width_familiarity(w, "role", {"aa"}, meta, 2)
                   for w in ("aa", "ab", "ba", "bb")]
        assert weights == [.25]*4
        assert assess({}, "FULL", 2142000, audit)["tests"]["DOC_OVER_FAIR"]["status"] == "UNASSESSABLE"


def owned_records():
    groups, serial = {}, "fghijklmnopqrstuvwxyz"
    literals = dict(zip("abcdefghijklmnopqrstuvwxyz", ("A"+c for c in "123456789abcdefghijklmnopq"), strict=True))
    for row, split, folds in grouped.owned_records():
        words, units, spans = map(list, (row["tokens"], row["units"], row["spans"]))
        physical = row["locus_id"].split(".", 1)[0]
        ordinal = groups.setdefault(physical, len(groups))
        prefix = serial[ordinal // len(serial)] + serial[ordinal % len(serial)]
        line = int(row["locus_id"].rsplit(".", 1)[1])
        if len(words) >= 6 and line % 2 == 0:
            for i, word in ((2, prefix+"a"), (3, "bcdab"+prefix)):
                words[i] = word
                units[i] = [literals[c] for c in word]
                spans[i] = [dict(start=j, end=j+1, code=literals[c], rule_line=1)
                            for j, c in enumerate(word)]
        yield row | dict(tokens=words, units=units, spans=spans), split, folds


def verify_producer_receipt(out, freeze, expected_path):
    previous.verify_producer_receipt(out, freeze, expected_path)


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 8 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(panel["support"]["passes"] for view in result["views"].values()
                   for panel in view["panels"].values())
        assert all(len(view["fits"]) == 5 for view in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["complete exact directed-facing roster and independent reconstruction",
                     "conditional normalization and normalized width/category reference",
                     "both full invented pipelines, strict groups and unfamiliar support",
                     "source-free inadequate-support control"]))
    print(out + "/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
