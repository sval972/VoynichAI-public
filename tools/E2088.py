"""Separate two-sign stop hazards from two-sign choice of next signs."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2086 as spelling

base, page, encode, markers = spelling.base, spelling.page, spelling.encode, spelling.markers
prior, reference = spelling.prior, spelling.reference
SOURCE, VIEWS = spelling.SOURCE, spelling.VIEWS
OUT = "results/E2088"
REG = "data/metadata/E2088_registration.json"
PROTOCOL = "experiments/E2088_TRIGRAM_CHOICE_STOP_PROTOCOL.md"
CODE = "tools/E2088.py"
HARD_SECONDS = 240
MODELS = ("ORDER1", "STOP2", "CHOICE2", "ORDER2", "CAL_CLOCK")
CONTRASTS = ((3, 1), (3, 2), (1, 0), (2, 0), (2, 1), (3, 0), (3, 4))
PANELS = {"full":(1000, 20), "novel":(150, 15), "novelty":(500, 20), "repeats":(500, 20)}


def law_crosses(first, second, audit):
    """Pair each learned stop hazard with either conditional letter row."""
    one = np.broadcast_to(first, second.shape)
    pairs = ((one, one), (second, one), (one, second), (second, second))
    tables = []
    for hazard, choice in pairs:
        if audit:
            mass = 1. - choice[:, :, -1:]
            quota = (1. - hazard[:, :, -1:]) / mass
            letters = choice[:, :, :-1] * quota
        else:
            letters = choice[:, :, :-1] / choice[:, :, :-1].sum(axis=2, keepdims=True)
            letters *= hazard[:, :, :-1].sum(axis=2, keepdims=True)
        table = np.concatenate((letters, hazard[:, :, -1:]), axis=2)
        assert table.min() > 0. and float(np.abs(table.sum(axis=2) - 1.).max()) < 1e-12
        tables.append(table)
    assert np.max(np.abs(tables[0] - one)) < 1e-12
    assert np.max(np.abs(tables[-1] - second)) < 1e-12
    return tables


def fitted_laws(build, cap, audit, budget):
    fit, diag = prior.fit(build, audit, budget)
    q = prior.whole
    tables = spelling.transitions(build, fit, audit)
    trigram_score, proof = spelling.related.trigram_model(build, fit, audit)
    role_tables, widths = {}, {}
    stock = sorted(fit["stock"])
    for role, spec in fit["base"].items():
        crosses = law_crosses(spec["trans"], tables[role], audit)
        role_tables[role] = crosses
        raw = []
        for table in crosses:
            calculated = spelling.width_arrays(spec["p0"], spec["trans"], table, cap, audit)
            if not raw:
                assert float(np.max(np.abs(calculated[0] - calculated[1]))) < 1e-12
            raw.append(calculated[1].tolist())
        common = spelling.width_reference.width_law(spec, fit["clock"], stock, fit["cells"][role],
                                                     fit["calibration"][role], cap, audit)[1]
        widths[role] = [*raw, common.tolist()]
        budget()

    @lru_cache(maxsize=20000)
    def bits(word, role):
        n = len(word)
        start = fit["base"][role]["p0"]
        tape = [q.EOS, *(q.INDEX[c] for c in word), q.EOS]
        edges = tuple(zip(tape, tape[1:], tape[2:]))
        common = log2(widths[role][-1][n])
        start_bit = log2(start[tape[1]])
        raw = [start_bit + fsum(log2(table[e]) for e in edges) for table in role_tables[role]]
        if audit:
            check = log2(spelling.related.prior_study.letter_probability(fit["base"][role], word))
            assert abs(raw[0] - check) < 1e-9 and abs(raw[3] - trigram_score(word, role)) < 1e-9
        shape = q.typed(word, audit)
        complete, _ = prior.familiar.probabilities(fit, dict(word=word, role=role, kind=shape), audit)
        scores = tuple(common + raw[i] - log2(w[n]) for i, w in enumerate(widths[role][:-1]))
        result = (*scores, log2(complete[3]))
        assert all(v <= common + 1e-9 for v in result)
        return result

    unfamiliar = {}
    for role in fit["base"]:
        scores = [bits(word, role) for word in stock]
        masses = [1. - fsum(2**row[i] for row in scores) for i in range(len(MODELS))]
        assert all(0. < p < 1. for p in masses)
        unfamiliar[role] = masses
        budget()
    return bits, fit["stock"], unfamiliar, dict(widths=widths, trigram=proof, full=diag,
                                                 stock_types=len(stock))


def summarize(book, panel, seed, audit):
    data = {
        g: [r for r in rows if (panel != "novel" or r[1]) and (panel != "repeats" or r[4] is not None)]
        for g, rows in book.items()
    }
    data = {g: rows for g, rows in data.items() if rows}
    slots, groups = sum(map(len, data.values())), len(data)
    required_slots, required_groups = PANELS[panel]
    ok = slots >= required_slots and groups >= required_groups
    if panel in ("full", "novel"):
        metrics = [(MODELS[i] + "_OVER_" + MODELS[j], lambda r, i=i, j=j: r[2][i] - r[2][j])
                   for i, j in CONTRASTS]
        margin = reference.MARGIN
    elif panel == "novelty":
        metrics = [(name, lambda r, i=i: r[1] - r[3][i]) for i, name in enumerate(MODELS)]
        margin = Fraction(5, 100)
    else:
        metrics = [(name, lambda r, i=i: r[4] - r[5][i]) for i, name in enumerate(MODELS)]
        margin = Fraction(5, 1000)
    tests = {}
    for i, (name, delta) in enumerate(metrics):
        tests[name] = dict(status="UNASSESSABLE")
        if ok:
            rates = {}
            for g, rows in data.items():
                mean = Fraction(str(fsum(map(delta, rows)))) / len(rows)
                rates[g] = [mean - reference.EPS, mean + reference.EPS]
            tests[name] = spelling.estimate(rates, seed + i, audit, margin)
    return dict(support=dict(slots=slots, groups=groups, passes=ok), tests=tests)


def verdict(views):
    primary = ("ORDER2_OVER_STOP2", "ORDER2_OVER_CHOICE2")
    choice, stop = ([view["panels"]["full"]["tests"][k]["status"] for view in views.values()]
                    for k in primary)
    positive, equivalent = ["POSITIVE"] * 2, ["EQUIVALENT"] * 2
    if choice == stop == positive:
        return "BOTH_CONTEXT_COMPONENTS_CONTRIBUTE"
    if choice == positive and stop == equivalent:
        return "CHOICE_CONTEXT_DOMINATES"
    if stop == positive and choice == equivalent:
        return "STOP_CONTEXT_DOMINATES"
    return "UNASSESSABLE" if "UNASSESSABLE" in choice + stop else "MIXED_OR_OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = prior.whole.project(entries[v], audit, budget)
        assert len(rows) == (5000, 12676)[vi]
        cap = max(len(r["word"]) for r in rows)
        cohort = {r["group"] for r in rows}
        fits, receipts = {}, {}
        for f in sorted({r["fold"] for r in rows}):
            build = [r for r in rows if r["fold"] != f]
            seen = {r["group"] for r in build}
            held = {g for g in cohort if folds[g] == f}
            assert seen and held and not seen & held and seen | held == cohort
            fits[f] = fitted_laws(build, cap, audit, budget)
            receipts[str(f)] = dict(train=sorted(seen), held=sorted(held), train_slots=len(build), fit=fits[f][-1])
            checkpoint(dict(stage="FIT_COMPLETE", view=v, fold=f, train_slots=len(build)))
        book = spelling.score(rows, fits, budget)
        seed = 2088000 + 1000 * vi
        views[v] = dict(fits=receipts, ledger=book, slots=len(rows), max_width=cap,
                        panels={k: summarize(book, k, seed + 100 * j, audit) for j, k in enumerate(PANELS)})
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    spelling.qualify()
    start = np.array([.45, .55])
    first = np.array([[.42, .38, .2], [.32, .48, .2]])
    hazards = np.array([[.65, .04], [.07, .62], [.12, .2]])
    next_a = np.array([[.20, .84], [.91, .18], [.64, .36]])
    two = np.stack(((1. - hazards) * next_a, (1. - hazards) * (1. - next_a), hazards), axis=2)

    def direct(w, table):
        tape = (2, *w, 2)
        return start[w[0]] * prod(table[a, b, c] for a, b, c in zip(tape, tape[1:], tape[2:]))

    for audit in (False, True):
        laws = law_crosses(first, two, audit)
        known = np.zeros((4, 6))
        advantages = np.zeros((2, 4))
        for n in range(1, 6):
            mass = np.array([[direct(w, table) for w in product(range(2), repeat=n)] for table in laws])
            known[:, n] = mass.sum(axis=1)
            p = mass / known[:, n, None]
            if n >= 3:
                for k, planted in enumerate((1, 2)):
                    advantages[k] += np.sum(p[planted] * np.log2(p[planted] / p), axis=1) / 3
        for i, table in enumerate(laws):
            expect = spelling.width_arrays(start, first, table, 5, audit)[1]
            assert np.max(np.abs(expect - known[i])) < 1e-13
        for k, planted in enumerate((1, 2)):
            assert abs(advantages[k, planted]) < 1e-13
            assert min(advantages[k, j] for j in range(4) if j != planted) > .02
        empty = summarize({}, "full", 2088000, audit)
        assert verdict({"a": dict(panels=dict(full=empty)), "b": dict(panels=dict(full=empty))}) == "UNASSESSABLE"


def verify_producer_receipt(out, freeze, expected_path):
    spelling.verify_producer_receipt(out, freeze, expected_path)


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
            for r, split, folds in prior.whole.fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(p["support"]["passes"] for v in result["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["two exact planted factor advantages", "direct small width enumeration",
                     "independent transition and width paths", "full-scale exact phase launches and support"]))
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
