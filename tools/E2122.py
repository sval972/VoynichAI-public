"""Test minimum fragment covers and matched-budget whole-tail cut pruning."""
from collections import defaultdict, Counter
from fractions import Fraction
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
from tools import E2119 as cuts, E2121 as fragments

fixed, grouped, memory = cuts.fixed, cuts.grouped, cuts.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
MARGIN = fixed.MARGIN
OUT = "results/E2122"
REG = "data/metadata/E2122_registration.json"
PROTOCOL = "experiments/E2122_WHOLE_TAIL_FRAGMENT_PRUNING_PROTOCOL.md"
CODE = "tools/E2122.py"
PANELS = {"ALL_TAIL": (200, 20), "INTERIOR_RUN": (200, 20)}
ALPHABET = fixed.typed.ALPHABET
RETENTION_MARGIN = .005


def seam_odds(sequences, alphabet, audit):
    """Exact ordering of the E2119 first-order seam scores."""
    count = Counter()
    sentinel = len(alphabet)
    for word in sequences:
        tape = (sentinel, *word, sentinel)
        count.update(zip(tape, tape[1:]))
    totals = [sum(count[i, j] for i in range(sentinel + 1)) for j in range(sentinel + 1)]
    denominator = 10 * sum(totals) + sentinel + 1

    def scaled(a, b):
        return denominator * count[a, b] + 20 * (10 * totals[b] + 1)

    odds = {(a, b): Fraction(scaled(sentinel, b) * scaled(a, sentinel), scaled(a, b))
            for a in range(sentinel) for b in range(sentinel)}
    if audit:
        start, laws = grouped.transitions(sequences, alphabet, True)
        one = laws[0, 0]
        norm = sum(scaled(sentinel, j) for j in range(sentinel))
        for (a, b), value in odds.items():
            assert abs(float(value / norm) / (one[a, sentinel] * start[b] / one[a, b]) - 1.) < 1e-12
    return {(alphabet[i], alphabet[j]): p for (i, j), p in odds.items()}


def reverse_levels(tape, fragments_by_last):
    """Independently calculate shortest covers of all prefixes from end events."""
    best = [0]
    for end, sign in enumerate(tape, 1):
        choices = (best[end - len(piece)] + 1 for piece in fragments_by_last[sign]
                   if tape.endswith(piece, 0, end))
        best.append(min(choices))
    return best


def pruning_loss(scores, recorded, amount, audit):
    if not amount:
        return Fraction()
    if audit:
        threshold = sorted(scores)[amount - 1]
        lower = sum(score < threshold for score in scores)
        tied = sum(score == threshold for score in scores)
        actual_below = sum(scores[c - 1] < threshold for c in recorded)
        actual_tied = sum(scores[c - 1] == threshold for c in recorded)
        return actual_below + Fraction(actual_tied * (amount - lower), tied)
    total = Counter(scores)
    hits = Counter(scores[at - 1] for at in recorded)
    lost = Fraction()
    remaining = amount
    for value, count in sorted(total.items()):
        taken = min(count, remaining)
        lost += Fraction(hits[value] * taken, count)
        remaining -= taken
        if remaining == 0:
            break
    assert remaining == 0
    return lost


def line_result(words, forward, reverse, odds, audit):
    tape = "".join(words)
    cuts = []
    at = 0
    for word in words[:-1]:
        at += len(word)
        cuts.append(at)
    levels = reverse_levels if audit else fragments.assemble
    left, right = levels(tape, forward), levels(tape[::-1], reverse)
    shortest = left[-1]
    assert shortest == right[-1] > 0
    invalid = {at for at in range(1, len(tape)) if left[at] + right[len(tape) - at] > shortest}
    full_cost = sum(levels(w, forward)[-1] for w in words) - shortest
    bad_cuts = sorted(set(cuts) & invalid)
    assert full_cost >= 0 and (not bad_cuts or full_cost > 0)
    assert len(invalid) <= len(tape) - shortest
    scores = [odds[a, b] for a, b in zip(tape, tape[1:])]
    reference_loss = pruning_loss(scores, cuts, len(invalid), audit)
    assert 0 <= reference_loss <= min(len(cuts), len(invalid))
    return dict(candidates=len(tape) - 1, cuts=cuts, invalid=invalid, joint_extra=full_cost,
                bad_cuts=bad_cuts, reference_loss=reference_loss, shortest=shortest)


def fit(rows, audit, budget):
    inner = [r for r in rows if r["role"] == "INTERIOR"]
    _, found, _ = grouped.fragment_inventory(inner, ALPHABET)
    stock = set(found) | set(ALPHABET)
    assert all(not set(piece) - set(ALPHABET) for piece in stock)
    words = [tuple(fixed.typed.INDEX[c] for c in r["word"]) for r in inner]
    odds = seam_odds(words, ALPHABET, audit)

    def buckets(pieces):
        if audit:
            out = defaultdict(list)
            for piece in sorted(pieces):
                out[piece[-1]].append(piece)
            return out
        return fragments.buckets(pieces)

    left, right = buckets(stock), buckets(piece[::-1] for piece in stock)
    evidence = dict(interior_fit_words=len(words), fragment_count=len(stock),
                    multi_sign=sum(len(p) > 1 for p in stock), fragment_sha256=sha256(encode(sorted(stock))).hexdigest(),
                    seam_rank_sha256=sha256(encode([[a, b, p.numerator, p.denominator]
                                                    for (a, b), p in sorted(odds.items())])).hexdigest())
    budget()
    return (left, right, odds, audit), evidence


def group_record(rows, model, budget):
    groups = defaultdict(list)
    for row in rows:
        groups[row["locus"]].append(row)
    panels = {key: dict(counts=Counter(), loss=Fraction(), issues=[], digest=sha256()) for key in PANELS}
    for line, values in sorted(groups.items()):
        budget()
        ordered = sorted(values, key=lambda r: r["i"])
        assert [r["i"] for r in ordered] == list(range(1, len(ordered) + 1))
        interior = [r for r in ordered if r["role"] == "INTERIOR"]
        assert len(interior) <= 1 or interior[-1]["i"] - interior[0]["i"] + 1 == len(interior)
        for name, selected in zip(PANELS, (ordered, interior), strict=True):
            panel = panels[name]
            counts = panel["counts"]
            counts["offered_lines"] += 1
            if not selected:
                counts["empty_lines"] += 1
                continue
            result = line_result([r["word"] for r in selected], *model)
            cuts, bad, extra = result["cuts"], result["bad_cuts"], result["joint_extra"]
            counts.update(lines=1, lines_with_cuts=int(bool(cuts)), candidate_cuts=result["candidates"],
                          genuine_cuts=len(cuts), pruned_positions=len(result["invalid"]), genuine_lost=len(bad),
                          joint_violations=int(bool(extra)), joint_only=int(bool(extra and not bad)))
            panel["loss"] += result["reference_loss"]
            panel["digest"].update(encode([line, result["candidates"], cuts, sorted(result["invalid"]), extra]))
            if extra:
                panel["issues"].append(dict(locus=line, length=result["candidates"] + 1, cuts=cuts,
                                            shortest=result["shortest"], extra=extra, bad_cuts=bad))
    result = {}
    fields = ("offered_lines", "empty_lines", "lines", "lines_with_cuts", "candidate_cuts", "genuine_cuts",
              "pruned_positions", "genuine_lost", "joint_violations", "joint_only")
    for name, panel in panels.items():
        counts, loss = panel["counts"], panel["loss"]
        assert counts["offered_lines"] == counts["lines"] + counts["empty_lines"]
        assert counts["joint_violations"] == len(panel["issues"])
        result[name] = dict(counts={k: counts[k] for k in fields}, reference_loss=[loss.numerator, loss.denominator],
                            joint_issues=panel["issues"], identity_sha256=panel["digest"].hexdigest())
    assert (result["ALL_TAIL"]["counts"]["genuine_cuts"] ==
            len(rows) - result["ALL_TAIL"]["counts"]["lines"])
    return dict(panels=result, all_words=len(rows))


def assess(book, panel, seed, audit):
    cells = {group: r["panels"][panel] for group, r in book.items() if r["panels"][panel]["counts"]["genuine_cuts"]}
    totals = {k: sum(r["panels"][panel]["counts"][k] for r in book.values())
              for k in next(iter(book.values()))["panels"][panel]["counts"]} if book else {}
    groups = len(cells)
    n = totals.get("lines_with_cuts", 0)
    mn, mg = PANELS[panel]
    passed = n >= mn and groups >= mg
    gain, coverage, loss = {}, {}, {}
    for group, item in cells.items():
        c = item["counts"]
        comparator = Fraction(*item["reference_loss"])
        loss[group] = c["genuine_lost"] / c["genuine_cuts"]
        coverage[group] = c["pruned_positions"] / c["candidate_cuts"]
        gain[group] = float((comparator - c["genuine_lost"]) / c["genuine_cuts"])
    tests = {}
    for index, (key, vector) in enumerate((("RETENTION", gain), ("PRUNED_SHARE", coverage), ("GENUINE_LOSS", loss))):
        tests[key] = memory.infer(vector, seed + index, audit, RETENTION_MARGIN) if passed else dict(status="UNASSESSABLE")
    useful = False
    if passed and tests["RETENTION"]["status"] == "POSITIVE":
        p = tests["PRUNED_SHARE"]["effect"]
        q = tests["GENUINE_LOSS"]["effect"]
        useful = min(p["mean"], p["deletion"][0]) >= .10 and max(q["mean"], q["deletion"][1]) <= .01
    return dict(support=dict(lines=n, groups=groups, passes=passed), counts=totals,
                losses=str(sum((Fraction(*x["panels"][panel]["reference_loss"]) for x in book.values()), Fraction())),
                tests=tests, useful=useful)


def verdict(views):
    full = [v["panels"]["ALL_TAIL"] for v in views.values()]
    if not all(p["support"]["passes"] for p in full):
        return "UNASSESSABLE"
    if any(p["counts"]["joint_violations"] for p in full):
        return "STRICT_CONSTRAINT_CONTRADICTED_USEFUL_PRUNING" if all(p["useful"] for p in full) else "STRICT_CONSTRAINT_CONTRADICTED"
    return "STRICT_CONSTRAINT_SURVIVES_USEFUL_PRUNING" if all(p["useful"] for p in full) else "STRICT_CONSTRAINT_SURVIVES_PRUNING_OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    projected = grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for vi, view in enumerate(VIEWS):
        rows = projected[view]
        assert len(rows) == (5000, 12676)[vi]
        groups = defaultdict(list)
        for row in rows:
            groups[row["group"]].append(row)
        fold_ids = sorted({r["fold"] for r in rows})
        assert len(fold_ids) == 5
        book, fits = {}, {}
        for fold in fold_ids:
            learned = [r for r in rows if r["fold"] != fold]
            train = {r["group"] for r in learned}
            query = {g for g in groups if folds[g] == fold}
            assert train and query and not train & query and train | query == set(groups)
            model, evidence = fit(learned, audit, budget)
            fits[str(fold)] = dict(train=sorted(train), held=sorted(query), train_slots=len(learned), fit=evidence)
            checkpoint(dict(stage="FIT_SEALED", view=view, fold=fold))
            for g in sorted(query):
                assert g not in book
                book[g] = group_record(groups[g], model, budget)
                checkpoint(dict(stage="GROUP_COMPLETE", view=view, group=g, n=book[g]["all_words"]))
        assert set(book) == set(groups)
        views[view] = dict(panels={p: assess(book, p, 2122000+1000*vi+100*j, audit)
                                  for j, p in enumerate(PANELS)}, ledger=book, fits=fits, full_words=len(rows))
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    from itertools import product, combinations
    pieces = {"a", "b", "c", "ab", "bc"}
    p = fragments.buckets(pieces)
    r = fragments.buckets(piece[::-1] for piece in pieces)
    end, reverse_end = defaultdict(list), defaultdict(list)
    for piece in pieces:
        end[piece[-1]].append(piece)
        reverse_end[piece[0]].append(piece[::-1])
    odds = {pair: Fraction(1) for pair in product("abc", repeat=2)}
    for audit, left, right in ((False, p, r), (True, end, reverse_end)):
        assert line_result(("a","b","c"), left, right, odds, audit)["joint_extra"] == 1
        assert not line_result(("a","b","c"), left, right, odds, audit)["bad_cuts"]
        assert line_result(("a","b"), left, right, odds, audit)["bad_cuts"] == [1]
        assert line_result(("ab","c"), left, right, odds, audit)["joint_extra"] == 0
        assert line_result(("abc",), left, right, odds, audit)["joint_extra"] == 0
        assert pruning_loss([Fraction(1)] * 3, [2], 2, audit) == Fraction(2,3)
        seam_odds([(0,1,1), (1,0), (2,1,0), (2,2)], tuple("abc"), audit)
    for n in range(1, 6):
        for tape in map("".join, product("abc", repeat=n)):
            for count in range(n):
                for cuts in combinations(range(1, n), count):
                    offsets = (0,*cuts,n)
                    words = tuple(tape[a:b] for a,b in zip(offsets,offsets[1:]))
                    x = line_result(words, p, r, odds, False)
                    y = line_result(words, end, reverse_end, odds, True)
                    assert x == y
                    if x["joint_extra"] == 0:
                        assert not x["bad_cuts"]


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
            for r, split, folds in grouped.owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("ALL_TAIL","INTERIOR_RUN"))
                   for v in result["views"].values())
        assert all(v["panels"]["ALL_TAIL"]["counts"]["pruned_positions"] > 0 for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["every position on one tape with no supplied widths or count",
                     "independent shortest-cover paths and exact fractional rank ties",
                     "individually feasible but jointly infeasible partitions and complete invented paths"]))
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
