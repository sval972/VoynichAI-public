"""Distinguish unfamiliar probability allocation from spelling within category."""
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2089 as grouped

spelling = grouped.spelling
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
reference = grouped.reference
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2090"
REG = "data/metadata/E2090_registration.json"
PROTOCOL = "experiments/E2090_COMMON_FAMILIARITY_PROTOCOL.md"
CODE = "tools/E2090.py"
HARD_SECONDS = 240
MODELS = ("GROUP1", "GROUP2", "TYPED2", "CAL_CLOCK", "HYBRID")
PANELS = {"full": (1000, 20), "novel": (150, 15), "familiar": (150, 15),
          "novelty": (500, 20), "repeats": (500, 20)}
ORIGINAL = (2, 3, 1, 4)
CONTRASTS = ((1, 0), (2, 3), (0, 3), (1, 3), (1, 2), (4, 0), (4, 1))


def category_fractions(probabilities, support, known):
    """Return conditional known mass while honoring exact category support."""
    assert 0 <= known <= support
    k = tuple(probabilities)
    if known == 0:
        assert all(x == 0. for x in k)
        return (0.,) * len(k)
    if known == support:
        assert all(abs(x - 1.) < 1e-10 for x in k)
        return (1.,) * len(k)
    assert all(0. < x < 1. for x in k)
    return k


def project_scores(raw, masses, unseen):
    q = tuple(1. - p for p in masses) if unseen else masses
    assert all(0. < p <= 1. for p in q)
    adjustments = tuple(log2(q[-1]) - log2(p) for p in q)
    fixed = tuple(b + a for b, a in zip(raw, adjustments, strict=True))
    hybrid = fixed[0] if unseen else fixed[1]
    alloc = log2(q[1]) - log2(q[0])
    assert fixed[3] == raw[3]
    assert abs((raw[1] - raw[0]) - (fixed[1] - fixed[0]) - alloc) < 1e-9
    return (*fixed, hybrid), alloc


def fitted_laws(build, cap, audit, budget):
    original, _ = grouped.fitted_laws(build, cap, audit, budget)
    bits, stock, original_novel, parent_fit = original
    by_width = defaultdict(list)
    for word in sorted(stock):
        by_width[len(word)].append(word)
    assert max(by_width) <= cap
    known, common_novel = {}, {}
    for role, widths in parent_fit["widths"].items():
        total_width = widths[2]
        cells = known[role] = [(0.,) * len(ORIGINAL)]
        for n in range(1, cap + 1):
            words = by_width[n]
            strips = [bits(w, role) for w in words]
            if audit:
                total = [fsum(2.**row[j] for row in strips) / total_width[n] for j in ORIGINAL]
            else:
                log_width = log2(total_width[n])
                total = [fsum(2.**(row[j] - log_width) for row in strips) for j in ORIGINAL]
            cells.append(category_fractions(total, len(grouped.ALPHABET)**n, len(words)))
        new = 1. - fsum(mass[-1] * width for mass, width in zip(cells, total_width, strict=True))
        assert 0. < new < 1. and abs(new - original_novel[role][4]) < 1e-10
        common_novel[role] = new
        budget()

    @lru_cache(maxsize=20000)
    def score(word, role):
        p = bits(word, role)
        raw = tuple(p[i] for i in ORIGINAL)
        unseen = word not in stock
        probs, alloc = project_scores(raw, known[role][len(word)], unseen)
        win = log2(parent_fit["widths"][role][2][len(word)])
        assert max(probs) <= win + 1e-9
        return probs, int(unseen), raw[1] - raw[0], alloc

    meta = dict(grouped_fit=parent_fit, known_fraction=known, common_novel=common_novel,
                stock_sizes={str(n): len(by_width[n]) for n in range(1, cap + 1)})
    return score, common_novel, meta


def score_rows(rows, fits, budget):
    by_group = defaultdict(list)
    prior_words = {}
    for i, row in enumerate(rows):
        if i % 256 == 0:
            budget()
        w, role, p = (row[k] for k in ("word", "role", "page"))
        predict, expected_novel, _ = fits[row["fold"]]
        adjusted, novel, raw_delta, allocation = predict(w, role)
        key = p, role
        last = prior_words.get(key)
        repeated = None if last is None else int(w == last)
        repeat_p = None if last is None else [2.**b for b in predict(last, role)[0]]
        ledger_id = sha256(encode([row["locus"], row["i"], w])).hexdigest()
        by_group[row["group"]].append([ledger_id, novel, adjusted, expected_novel[role],
                                       repeated, repeat_p, raw_delta, allocation])
        prior_words[key] = w
    return dict(by_group)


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
        keys += [("RAW_GROUP2_OVER_GROUP1", lambda row: row[6]),
                 ("ALLOCATION_GROUP2_OVER_GROUP1", lambda row: row[7])]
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
    results = [v["panels"]["novel"]["tests"]["GROUP2_OVER_GROUP1"]["status"] for v in views.values()]
    if results == ["NEGATIVE"] * 2:
        return "LOSS_PERSISTS"
    if results == ["POSITIVE"] * 2:
        return "GAIN_RECOVERED"
    if all(r in ("POSITIVE", "EQUIVALENT") for r in results):
        return "LOSS_ABSORBED"
    return "UNASSESSABLE" if "UNASSESSABLE" in results else "OPEN"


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
        book = score_rows(rows, fits, budget)
        seed = 2090000 + 1000 * vi
        views[v] = dict(fits=receipts, ledger=book, slots=len(rows), max_width=cap,
                        panels={k: assess(book, k, seed + 100 * j, audit) for j, k in enumerate(PANELS)})
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    grouped.qualify()
    assert category_fractions([0.] * 4, 2, 0) == (0.,) * 4
    assert category_fractions([1.] * 4, 2, 2) == (1.,) * 4
    data = ((.2, .35, .3, .25), (.2, .35, .2, .25),
            (.3, .15, .25, .25), (.3, .15, .25, .25))
    p = (0.4, 0.7, 0.5, 0.5)
    corrected = [project_scores(tuple(map(log2, row)), p, i >= 2) for i, row in enumerate(data)]
    for i in range(len(MODELS)):
        assert abs(fsum(2.**row[0][i] for row in corrected) - 1.) < 1e-12
        assert abs(fsum(2.**row[0][i] for row in corrected[2:]) - .5) < 1e-12
    standardized, alloc = corrected[2]
    assert abs(alloc + 1.) < 1e-12 and abs(standardized[0] - standardized[1]) < 1e-12
    p = (0.5,) * 4
    second = ((.25, .25, .25, .25), (.25, .25, .25, .25),
              (.25, .05, .25, .25), (.25, .45, .25, .25))
    exact = [project_scores(tuple(map(log2, row)), p, i >= 2) for i, row in enumerate(second)]
    assert all(alloc == 0. for _, alloc in exact)
    for i in range(len(MODELS)):
        assert abs(fsum(2.**row[0][i] for row in exact) - 1.) < 1e-12
        assert abs(fsum(2.**row[0][i] for row in exact[2:]) - .5) < 1e-12
    assert abs(exact[2][0][1] - exact[2][0][0] - log2(.2)) < 1e-12
    no = assess({}, "novel", 2090100, True)
    assert verdict({"a": dict(panels=dict(novel=no)), "b": dict(panels=dict(novel=no))}) == "UNASSESSABLE"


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
                 complete=receipt, checks=["separate exact mass-only and within-class disadvantages",
                     "impossible-category and complete hybrid normalization", "both full mapped invented paths",
                     "whole-word and scalar category score identity"]))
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
