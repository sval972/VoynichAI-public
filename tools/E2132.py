"""Test the role of reversible fragment transitions in complete word forecasts."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2089 as grouped, E2090 as category, E2131 as direction

spelling = grouped.spelling
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
reference = grouped.reference
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2132"
REG = "data/metadata/E2132_registration.json"
PROTOCOL = "experiments/E2132_WHOLE_WORD_GROUP_DIRECTION_PROTOCOL.md"
CODE = "tools/E2132.py"
HARD_SECONDS = 240
MODELS = ("REV_GROUP", "DIR_GROUP", "DIR_GROUP2", "TYPED2", "CAL_CLOCK")
PANELS = category.PANELS
CONTRASTS = ((1, 0), (1, 4), (0, 4), (1, 3), (0, 3), (2, 1), (2, 3))


def equalize(raw, masses, unfamiliar, width_log):
    category_mass = tuple(1. - p for p in masses) if unfamiliar else tuple(masses)
    assert all(0. < p <= 1. for p in category_mass)
    goal = log2(category_mass[-1])
    scores = tuple(b + goal - log2(p) for b, p in zip(raw, category_mass, strict=True))
    scores = (*scores[:-1], raw[-1])
    assert max(scores) <= width_log + goal + 1e-9
    allocation = log2(category_mass[1]) - log2(category_mass[0])
    assert abs((raw[1] - raw[0]) - (scores[1] - scores[0]) - allocation) < 1e-9
    return scores, allocation


def fitted_laws(build, cap, audit, budget):
    typed, stock, typed_novel, typed_info = spelling.fitted_laws(build, cap, audit, budget)
    keys, parts, fallback = grouped.fragment_inventory(build, grouped.ALPHABET)
    assert len(keys) <= 96 and all(set(s) <= set(grouped.ALPHABET) for s in parts)
    index = {u: i for i, u in enumerate(keys)}
    prefixes = {c: [i for i, s in enumerate(parts) if s.startswith(c)] for c in grouped.ALPHABET}
    all_widths, params = {}, {}
    for role in typed_info["widths"]:
        sequences = [tuple(index[u] for u in r["units"]) for r in build if r["role"] == role]
        start, pair = direction.fit_grouped(sequences, parts, audit)
        direct_start, orders = grouped.transitions(sequences, parts, audit)
        assert np.array_equal(start, direct_start) and np.array_equal(pair[1], orders[0])
        laws = (*pair, orders[1])
        all_widths[role] = [grouped.output_width(start, law, parts, cap, audit).tolist() for law in laws]
        params[role] = (start, pair, orders)
        budget()

    @lru_cache(maxsize=20000)
    def raw_bits(word, role):
        start, pair, orders = params[role]
        rev_dir, count = grouped.surface(word, start, pair, parts, prefixes, audit)
        dir_long, check = grouped.surface(word, start, orders, parts, prefixes, audit)
        assert count == check and rev_dir[1] == dir_long[0]
        raw = (*rev_dir, dir_long[1])
        n = len(word)
        common = log2(typed_info["widths"][role][2][n])
        group_bits = tuple(common + log2(p / widths[n])
                           for p, widths in zip(raw, all_widths[role], strict=True))
        _, longer, clock = typed(word, role)
        assert max(*group_bits, longer, clock) <= common + 1e-9
        return (*group_bits, longer, clock)

    by_width = defaultdict(list)
    for word in sorted(stock):
        by_width[len(word)].append(word)
    assert max(by_width) <= cap
    known, common_novel = {}, {}
    for role, widths in typed_info["widths"].items():
        total = widths[2]
        cells = known[role] = [(0.,)*len(MODELS)]
        for n in range(1, cap + 1):
            strings = by_width[n]
            rows = [raw_bits(word, role) for word in strings]
            if audit:
                seen = [fsum(2.**r[i] for r in rows) / total[n] for i in range(len(MODELS))]
            else:
                width_log = log2(total[n])
                seen = [fsum(2.**(r[i] - width_log) for r in rows) for i in range(len(MODELS))]
            cells.append(category.category_fractions(seen, len(grouped.ALPHABET)**n, len(strings)))
        new = 1. - fsum(p[-1]*w for p, w in zip(cells, total, strict=True))
        assert 0. < new < 1. and abs(new - typed_novel[role][2]) < 1e-10
        common_novel[role] = new
        budget()

    @lru_cache(maxsize=20000)
    def predict(word, role):
        raw = raw_bits(word, role)
        n = len(word)
        unfamiliar = word not in stock
        width_log = log2(typed_info["widths"][role][2][n])
        scores, move = equalize(raw, known[role][n], unfamiliar, width_log)
        return scores, int(unfamiliar), raw[1] - raw[0], move

    meta = dict(group_widths=all_widths, common_widths={r:w[2] for r,w in typed_info["widths"].items()},
                known_fraction=known, common_novel=common_novel,
                inventory_hash=sha256(encode(list(zip(keys, parts, strict=True)))).hexdigest(),
                stock_hash=sha256(encode(sorted(stock))).hexdigest(), literal_fallback=fallback,
                stock_sizes={str(n):len(by_width[n]) for n in range(1,cap+1)})
    return predict, common_novel, meta


def assess(book, panel, seed, audit):
    def keep(row):
        if panel == "novel":
            return row[1] == 1
        if panel == "familiar":
            return row[1] == 0
        return panel != "repeats" or row[4] is not None

    data = {g: [r for r in rows if keep(r)] for g, rows in book.items()}
    data = {g: rows for g, rows in data.items() if rows}
    slots, groups = sum(map(len, data.values())), len(data)
    s, g = PANELS[panel]
    ok = slots >= s and groups >= g
    if panel == "novelty":
        keys = [("COMMON", lambda row: row[1] - row[3])]
        margin = Fraction(5, 100)
    elif panel == "repeats":
        keys = [(m, lambda row, i=i: row[4] - row[5][i]) for i, m in enumerate(MODELS)]
        margin = Fraction(5, 1000)
    else:
        keys = [(MODELS[i] + "_OVER_" + MODELS[j], lambda row, i=i, j=j: row[2][i] - row[2][j])
                for i, j in CONTRASTS]
        keys += [("RAW_DIR_OVER_REV", lambda row: row[6]),
                 ("ALLOCATION_DIR_OVER_REV", lambda row: row[7])]
        margin = reference.MARGIN
    tests = {}
    for i, (m, metric) in enumerate(keys):
        tests[m] = dict(status="UNASSESSABLE")
        if ok:
            sums = {}
            for g, rows in data.items():
                delta = Fraction(str(fsum(map(metric, rows)))) / len(rows)
                sums[g] = [delta - reference.EPS, delta + reference.EPS]
            tests[m] = spelling.estimate(sums, seed + i, audit, margin)
    return dict(support=dict(slots=slots, groups=groups, passes=ok), tests=tests)


def verdict(views):
    tests = [r["panels"][panel]["tests"] for r in views.values() for panel in ("full", "novel")]
    main = [t["DIR_GROUP_OVER_REV_GROUP"]["status"] for t in tests]
    if "UNASSESSABLE" in main:
        return "UNASSESSABLE"
    direction_better = all(t["DIR_GROUP_OVER_CAL_CLOCK"]["status"] == "POSITIVE" for t in tests)
    reversible_better = all(t["REV_GROUP_OVER_CAL_CLOCK"]["status"] == "POSITIVE" for t in tests)
    if main == ["POSITIVE"] * 4 and direction_better:
        return "DIRECTED_GROUP_WORD_ADVANTAGE"
    if main == ["NEGATIVE"] * 4 and reversible_better:
        return "REVERSIBLE_GROUP_WORD_ADVANTAGE"
    if main == ["EQUIVALENT"] * 4 and direction_better and reversible_better:
        return "REVERSIBLE_GROUP_WORD_PARITY"
    return "OPEN_OR_MIXED"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    by_view = grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = by_view[v]
        assert len(rows) == (5000, 12676)[vi]
        cap = max(len(r["word"]) for r in rows)
        cohort = {r["group"] for r in rows}
        fits, receipts = {}, {}
        for f in sorted({r["fold"] for r in rows}):
            build = [r for r in rows if r["fold"] != f]
            fit_groups = {r["group"] for r in build}
            held = {g for g in cohort if folds[g] == f}
            assert fit_groups and held and not fit_groups & held and fit_groups | held == cohort
            fits[f] = fitted_laws(build, cap, audit, budget)
            receipts[str(f)] = dict(train=sorted(fit_groups), held=sorted(held), train_slots=len(build), fit=fits[f][-1])
            checkpoint(dict(stage="FIT_COMPLETE", view=v, fold=f, train_slots=len(build)))
        book = category.score_rows(rows, fits, budget)
        seed = 2132000 + 1000 * vi
        views[v] = dict(fits=receipts, ledger=book, slots=len(rows), max_width=cap,
                        panels={k: assess(book, k, seed + 100 * j, audit) for j, k in enumerate(PANELS)})
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    category.qualify()
    direction.qualify()
    original = ((.1,.15,.2,.3,.25), (.1,.35,.3,.2,.25),
                (.6,.3,.1,.25,.25), (.2,.2,.4,.25,.25))
    totals = (.2,.5,.5,.5,.5)
    fixed = [equalize(tuple(map(log2,row)), totals, i>=2, 0.) for i,row in enumerate(original)]
    for i in range(len(MODELS)):
        assert abs(fsum(2.**z[0][i] for z in fixed)-1.)<1e-12
        assert abs(fsum(2.**z[0][i] for z in fixed[2:])-.5)<1e-12
    for i, row in enumerate(original):
        assert abs(log2(row[1]/row[0])-(fixed[i][0][1]-fixed[i][0][0])-fixed[i][1])<1e-12
    no = assess({}, "novel", 2132000, True)
    assert verdict({v: dict(panels=dict(novel=no, full=no)) for v in VIEWS}) == "UNASSESSABLE"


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
            for r, split, folds in grouped.owned_records():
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
                 complete=receipt, checks=["E2090 width and familiarity normalization controls",
                     "closed-path direction, symmetric group flows and shared stops",
                     "both full mapped invented paths", "whole-word and category score identities"]))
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
