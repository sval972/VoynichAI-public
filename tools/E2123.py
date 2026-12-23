"""Test relative enrichment of canonical-compatible one-sign variants."""
from collections import defaultdict, Counter
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2119 as cuts, E2117 as ordered

fixed, grouped, memory = cuts.fixed, cuts.grouped, cuts.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
OUT = "results/E2123"
REG = "data/metadata/E2123_registration.json"
PROTOCOL = "experiments/E2123_TYPED_CANONICAL_RELATIVE_COMPOSITION_PROTOCOL.md"
CODE = "tools/E2123.py"
PANELS = {"NEAR": (200, 15, 30, 10), "LATER": (200, 15, 30, 10), "SAME_LINE": (150, 15, 20, 8)}
CONTRASTS = ("COMPOSITION", "TYPED_ONLY_EXCESS", "TOTAL_RELATIVE_EXCESS", "CANONICAL_ONE_EXCESS")
MARGIN = .005


def shape(word):
    return len(word), word.startswith("q"), word.endswith("y")


def edit_distance(left, right):
    costs = list(range(len(right) + 1))
    for i, a in enumerate(left, 1):
        next_row = [i]
        for j, b in enumerate(right, 1):
            next_row.append(min(next_row[-1] + 1, costs[j] + 1, costs[j-1] + int(a != b)))
        costs = next_row
    return costs[-1]


@lru_cache(maxsize=40000)
def category(anchor, target, audit):
    word, units = anchor
    other, other_units = target
    if ordered.relation(word, other) != "near":
        return "OUTSIDE"
    if audit:
        distance = edit_distance(units, other_units)
        assert distance > 0
        one = distance == 1
    elif len(units) == len(other_units):
        assert units != other_units
        one = sum(a != b for a, b in zip(units, other_units, strict=True)) == 1
    else:
        shorter, longer = sorted((units, other_units), key=len)
        one = len(longer) == len(shorter) + 1 and any(
            longer[:j] + longer[j+1:] == shorter for j in range(len(longer)))
    return "CANONICAL_ONE" if one else "TYPED_ONLY"


def reference(anchor, stock, audit):
    counts = Counter()
    size = stock.total()
    assert stock[anchor] > 0
    if audit:
        donors = list(stock.elements())
        donors.remove(anchor)
        for donor in donors:
            counts[category(anchor, donor, True)] += 1
    else:
        for donor, n in stock.items():
            counts[category(anchor, donor, False)] += n - int(donor == anchor)
    assert counts.total() == size - 1
    return counts["CANONICAL_ONE"], counts["TYPED_ONLY"], size - 1


def factors(label, a, b, n):
    assert a > 0 and b > 0 and a + b <= n
    verified = int(label == "CANONICAL_ONE")
    typed_only = int(label == "TYPED_ONLY")
    total = verified + typed_only
    return (verified - Fraction(a, a+b) * total, typed_only - Fraction(b,n),
            total - Fraction(a+b,n), verified - Fraction(a,n))


def group_record(rows, audit, budget):
    tapes = defaultdict(list)
    for row in sorted(rows, key=lambda r: (r["page"], r["source_line_start"], r["i"])):
        tapes[row["page"], row["role"]].append(row)
    panel_counts = {p: Counter() for p in PANELS}
    totals = {p: [Fraction() for _ in CONTRASTS] for p in PANELS}
    census = Counter()
    fingerprints = []
    for (page_id, role), tape in sorted(tapes.items()):
        stocks = defaultdict(Counter)
        for row in tape:
            w,u = row["word"], row["units"]
            stocks[shape(w)][w,u] += 1
        references = {}
        for lag, left, right in ordered.pairs(tape, audit):
            census["available"] += 1
            if census["available"] % 256 == 0:
                budget()
            a = (left["word"], left["units"])
            b = (right["word"], right["units"])
            cell = shape(a[0])
            if shape(b[0]) != cell:
                census["other_shape"] += 1
                continue
            census["same_shape"] += 1
            key = (cell, a)
            if key not in references:
                references[key] = reference(a, stocks[cell], audit)
            can, typed, size = references[key]
            assert size >= 1
            if not can or not typed:
                reason = "no_classes" if not can and not typed else ("canonical_only" if can else "typed_only")
                census[reason] += 1
                continue
            census["responsive"] += 1
            label = category(a, b, audit)
            values = factors(label, can, typed, size)
            panels = ("NEAR",) if lag <= 3 else ("LATER",)
            if lag <= 3 and left["locus"] == right["locus"]:
                panels += ("SAME_LINE",)
            for p in panels:
                panel_counts[p][label] += 1
                for i, value in enumerate(values):
                    totals[p][i] += value
            key = (page_id, role, lag, left["source_line_start"], left["i"],
                   right["source_line_start"], right["i"], label, can, typed, size)
            fingerprints.append(key)
    assert census["available"] == census["other_shape"] + census["same_shape"]
    assert census["same_shape"] == sum(census[k] for k in ("no_classes", "canonical_only", "typed_only", "responsive"))
    assert census["responsive"] == sum(panel_counts[p].total() for p in ("NEAR","LATER"))
    return dict(all_words=len(rows), census={k:census[k] for k in ("available","other_shape","same_shape",
                    "no_classes","canonical_only","typed_only","responsive")},
                panels={p:dict(counts={k:panel_counts[p][k] for k in ("CANONICAL_ONE","TYPED_ONLY","OUTSIDE")},
                    effects=[[f.numerator, f.denominator] for f in totals[p]]) for p in PANELS},
                identity_sha256=sha256(encode(sorted(fingerprints))).hexdigest())


def assess(book, panel, seed, audit):
    cells = {g: r["panels"][panel] for g, r in book.items() if sum(r["panels"][panel]["counts"].values())}
    eligible = {g: sum(z["counts"].values()) for g, z in cells.items()}
    events = {g: z["counts"]["CANONICAL_ONE"] + z["counts"]["TYPED_ONLY"] for g, z in cells.items()}
    n, groups = sum(eligible.values()), len(cells)
    total_events = sum(events.values())
    event_groups = sum(n > 0 for n in events.values())
    thresholds = PANELS[panel]
    passed = all(x >= y for x,y in zip((n,groups,total_events,event_groups),thresholds,strict=True))
    tests = {}
    for i, contrast in enumerate(CONTRASTS):
        values = {g: float(Fraction(*r["effects"][i]) / eligible[g]) for g,r in cells.items()}
        tests[contrast] = memory.infer(values, seed+i, audit, MARGIN) if passed else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n, groups=groups, near_events=total_events, event_groups=event_groups, passes=passed),
                class_counts={k: sum(r["counts"][k] for r in cells.values())
                              for k in ("CANONICAL_ONE","TYPED_ONLY","OUTSIDE")}, tests=tests)


def verdict(views):
    panels = [v["panels"]["NEAR"] for v in views.values()]
    if not all(p["support"]["passes"] for p in panels):
        return "UNASSESSABLE"
    status = {k: tuple(p["tests"][k]["status"] for p in panels) for k in CONTRASTS}
    positive = ("POSITIVE",) * 2
    if status["COMPOSITION"] == positive:
        if status["TYPED_ONLY_EXCESS"] == positive:
            return "CANONICAL_SHIFT_WITH_EXCESS_TYPED_ONLY"
        return "CANONICAL_COMPATIBILITY_SHIFT"
    if status["COMPOSITION"] == ("NEGATIVE",) * 2:
        return "TYPED_ONLY_RELATIVE_SHIFT"
    if status["TYPED_ONLY_EXCESS"] == positive:
        if status["COMPOSITION"] == ("EQUIVALENT",) * 2 and status["TOTAL_RELATIVE_EXCESS"] == positive:
            return "PROPORTIONAL_TYPED_ENRICHMENT_COMPATIBLE"
        return "CANONICAL_ONLY_BROKEN_COMPOSITION_OPEN"
    return "OPEN_OR_MIXED"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    projected = grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for vi, view in enumerate(VIEWS):
        rows = projected[view]
        assert len(rows) == (5000, 12676)[vi]
        groups = defaultdict(list)
        for row in rows:
            assert row["fold"] == folds[row["group"]]
            groups[row["group"]].append(row)
        assert len({folds[g] for g in groups}) == 5
        book = {}
        for g, material in sorted(groups.items()):
            book[g] = group_record(material, audit, budget)
            checkpoint(dict(stage="GROUP_COMPLETE", view=view, group=g, n=book[g]["census"]["responsive"]))
        views[view] = dict(panels={p: assess(book, p, 2123000+1000*vi+100*j, audit)
                                  for j,p in enumerate(PANELS)}, ledger=book, full_words=len(rows))
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    same = "ac", ("A1","A3")
    can = "ad", ("A1","A4")
    typed = "ab", ("Z7",)
    neither = "dc", ("Z4", "Z3", "Z5")
    stock = Counter({same:3, can:2, typed:1, neither:1})
    for audit in (False,True):
        assert category(same,can,audit) == "CANONICAL_ONE"
        assert category(same,typed,audit) == "TYPED_ONLY"
        assert category(same,same,audit) == "OUTSIDE"
        assert category(same,neither,audit) == "TYPED_ONLY"
        assert reference(same,stock,audit) == (2,2,6)
        assert category(("aaa",("X","Y")),("aba",("Z","X","Y")),audit) == "CANONICAL_ONE"
    q = (Fraction(1,5),Fraction(2,5),Fraction(2,5))
    class_order = ("CANONICAL_ONE","TYPED_ONLY","OUTSIDE")
    values = [factors(label,1,2,5) for label in class_order]
    base = [sum(w*t for w,t in zip(q,vector,strict=True)) for vector in zip(*values)]
    assert base == [Fraction()]*len(CONTRASTS)
    for rate in (Fraction(), Fraction(1,9), Fraction(5,8), Fraction(1)):
        for donation, is_canonical in (((1,0,0),True),
                                      ((Fraction(1,3),Fraction(2,3),0),False)):
            weights = [(1-rate)*mass + rate*extra for mass,extra in zip(q,donation,strict=True)]
            assert sum(weights) == 1
            outcomes = [sum(w*t for w,t in zip(weights,vector,strict=True)) for vector in zip(*values)]
            if is_canonical:
                assert outcomes[0] == rate*Fraction(2,3) and outcomes[1] == -rate*Fraction(2,5)
            else:
                assert outcomes[0] == 0 and outcomes[1] == rate*Fraction(4,15)
    for v in (False,True):
        assert assess({}, "NEAR", 2123000, v)["tests"]["COMPOSITION"]["status"] == "UNASSESSABLE"


def owned_records():
    fixtures = (
        ("ac", ("A1","A3"), (1,1)),
        ("ad", ("A1","A4"), (1,1)),
        ("ac", ("A1","A3"), (1,1)),
        ("ab", ("Z7",), (2,)),
        ("ad", ("A1","A4"), (1,1)),
    )
    for row, split, folds in grouped.owned_records():
        tokens = list(row["tokens"][:1])
        units = list(row["units"][:1])
        spans = list(row["spans"][:1])
        offset = int(row["locus_id"].rsplit(".",1)[1])
        for i in range(1,len(row["tokens"])):
            word, codes, widths = fixtures[(i+offset) % len(fixtures)]
            at, segments = 0, []
            for u,n in zip(codes,widths,strict=True):
                segments.append(dict(start=at,end=at+n,code=u,rule_line=1))
                at += n
            assert len(word) == at
            tokens.append(word)
            units.append(list(codes))
            spans.append(segments)
        yield row | dict(tokens=tokens,units=units,spans=spans), split, folds


def verify_producer_receipt(out, freeze, expected_path):
    fixed.verify_producer_receipt(out, freeze, expected_path)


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
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("NEAR","LATER"))
                   for v in result["views"].values())
        assert all(min(v["panels"]["NEAR"]["class_counts"][c] for c in ("CANONICAL_ONE","TYPED_ONLY"))>0 for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["matching exact word shape at unchanged recorded same-role lags",
                     "independent canonical edit distances and leave-one cell counts",
                     "exact mixture signatures, no-support control and full invented source paths"]))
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
