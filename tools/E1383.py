"""Compare substitution recombination on common TRAIN loci."""
from collections import defaultdict
from fractions import Fraction as F
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1382 as prior

base, VIEWS = prior.base, prior.VIEWS
OUT = "results/E1383"
REG = "data/metadata/E1383_registration.json"


def paired_loci(left, right, audit):
    if not audit:
        return sorted(left.keys() & right.keys())
    a, b = iter(sorted(left)), iter(sorted(right))
    x, y = next(a, None), next(b, None)
    shared = []
    while x is not None and y is not None:
        if x == y:
            shared.append(x)
            x, y = next(a, None), next(b, None)
        elif x < y:
            x = next(a, None)
        else:
            y = next(b, None)
    return shared


def records(frame, split, folds, view):
    identities, rows = {}, {}
    for raw in frame:
        row = prior.old.u.admit(raw, split)
        locus, group = row["locus"], row["group"]
        assert locus not in rows and folds[group] == raw["fold"]
        identities[locus] = row
        rows[locus] = dict(group=group, fold=raw["fold"], words=prior.old.u.words(raw["line"])[1:])
    assert len({r["source_index"] for r in identities.values()}) == len(rows)
    assert len(rows) == {"ZL_EVA": 682, "IT_EVA": 1575}[view]
    return rows, identities


def measure(rows, fits, audit):
    groups = defaultdict(list)
    folds = {}
    for row in rows:
        group = row["group"]
        groups[group].append(row["words"])
        assert folds.setdefault(group, row["fold"]) == row["fold"]
    return {g: prior.summarize_group(tails, fits[folds[g]], audit) for g, tails in sorted(groups.items())}


def supported(groups, rows):
    expected = [F(rows[g]["expected"]["recombined"]) for g in groups]
    pairs = sum(rows[g]["pairs"] for g in groups)
    positive = sum(e > 0 for e in expected)
    total = sum(expected, F())
    return dict(pairs=pairs, positive_groups=positive, expected=str(total),
                passes=pairs >= 1000 and positive >= 20 and total >= 20)


def residual(row):
    return 1000 * (row["observed"]["recombined"] - F(row["expected"]["recombined"])) / row["pairs"]


def common_groups(zl, it):
    return [g for g in sorted(zl.keys() & it.keys()) if zl[g]["pairs"] and it[g]["pairs"]]


def compare(zl, it, groups, audit):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    values = [(g, residual(zl[g]), residual(it[g])) for g in groups]
    out, means = {}, {}
    for index, key in enumerate((*VIEWS, "gap")):
        contributions = [(a, b, b-a)[index] for _, a, b in values]
        rows = [dict(group=g, glyphs=1, gain_bits=float(d)) for g, d in zip(groups, contributions, strict=True)]
        means[key] = sum(contributions, F()) / len(groups)
        out[key] = sampler(rows, 1383000)["summary"]
        assert abs(out[key]["mean"] - float(means[key])) < 1e-10
    assert means["gap"] == means[VIEWS[1]] - means[VIEWS[0]]
    return out, means


def evaluate(read, audit, original):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    records_by_view = {v: records(read(f"results/E1165/v1/{v}/frame.json.gz"), split, folds, v) for v in VIEWS}
    zl, it = (records_by_view[v][0] for v in VIEWS)
    common = paired_loci(zl, it, audit)
    assert all((zl[k]["group"], zl[k]["fold"]) == (it[k]["group"], it[k]["fold"]) for k in common)
    ledgers = {}
    for v, (rows, _) in records_by_view.items():
        full, match = list(rows.values()), [rows[k] for k in common]
        full_fit = prior.fit_sets(full, audit)
        ledgers[v] = dict(full=measure(full, full_fit, audit), evaluation=measure(match, full_fit, audit),
                          matched=measure(match, prior.fit_sets(match, audit), audit))
        assert all(ledgers[v]["matched"][g]["pairs"] == r["pairs"] for g, r in ledgers[v]["evaluation"].items())
    groups = common_groups(*(ledgers[v]["matched"] for v in VIEWS))
    support = {v: supported(groups, ledgers[v]["matched"]) for v in VIEWS}
    result = dict(outcome="UNASSESSABLE_SUPPORT", common_loci=common, paired_groups=groups, support=support,
                  identities={v: ids for v, (_, ids) in records_by_view.items()}, ledgers=ledgers)
    if not all(s["passes"] for s in support.values()):
        return result
    full = {v: sum((residual(r) for r in ledgers[v]["full"].values() if r["pairs"]), F()) /
            sum(r["pairs"] > 0 for r in ledgers[v]["full"].values()) for v in VIEWS}
    for v in VIEWS:
        assert abs(float(full[v]) - original[v]["recombined"]["mean"]) < 1e-10
    full_gap = full[VIEWS[1]] - full[VIEWS[0]]
    evaluation, evaluation_means = compare(*(ledgers[v]["evaluation"] for v in VIEWS), groups, audit)
    matched, matched_means = compare(*(ledgers[v]["matched"] for v in VIEWS), groups, audit)
    evaluation_change = evaluation_means["gap"] - full_gap
    fitting_change = matched_means["gap"] - evaluation_means["gap"]
    assert full_gap + evaluation_change + fitting_change == matched_means["gap"]
    gap = matched["gap"]
    outcome = "UNRESOLVED"
    if gap["mean"] > 5 and gap["low"] > 0:
        outcome = "IT_PERSISTS"
    elif gap["mean"] < -5 and gap["high"] < 0:
        outcome = "ZL_PERSISTS"
    elif gap["low"] >= -5 and gap["high"] <= 5:
        outcome = "SMALL_COMMON_GAP"
    return result | dict(outcome=outcome, evaluation=evaluation, matched=matched,
                         full={v: str(x) for v, x in full.items()}, full_gap=str(full_gap),
                         evaluation_change=str(evaluation_change), fitting_change=str(fitting_change))


def selfcheck(audit):
    prior.selfcheck(audit)
    assert paired_loci({k: None for k in "afg"}, {k: None for k in "bfgq"}, audit) == ["f", "g"]
    assert paired_loci({}, {"x": None}, audit) == []
    a, b = dict(pairs=100, observed={"recombined": 3}, expected={"recombined": "2"}), dict(
        pairs=200, observed={"recombined": 1}, expected={"recombined": "2"})
    zl, it = {"a": a, "b": b, "only": a}, {"a": b, "b": b, "only": {"pairs": 0}}
    groups = common_groups(zl, it)
    assert groups == ["a", "b"] and not supported(groups, zl)["passes"]
    assert compare(zl, it, groups, audit)[1]["gap"] == F(-15, 2)


def main(audit, preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed == prior.prior.sources() and all(base.sha(p) == h for p, h in reg["bindings"].items())
    original = base.load("data/metadata/E1382_exposure_and_closure.json")
    assert original["closed"] and original["auditor"]["status"] == "AUDIT_PASS"
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: matching, paired contrasts and exact counts passed")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(p):
                assert p in allowed and p not in consumed and time.monotonic() - start < 90
                journal.write(json.dumps(dict(path=p, digest=allowed[p])) + "\n")
                journal.flush()
                consumed.append(p)
                return json.loads(prior.archive.read_once(p, allowed[p], cap=4*1024**2))

            result = evaluate(read, audit, original["auditor"]["summaries"])
        assert set(consumed) == set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "paired recombination")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < 4*1024**2
        base.write(output, result, True)
        assert time.monotonic() - start < 90
        summary = {k: result[k] for k in ("support", "matched", "evaluation", "full_gap", "evaluation_change",
                   "fitting_change") if k in result}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], **summary,
                       common_loci=len(result["common_loci"]), paired_groups=len(result["paired_groups"]),
                       outputs={output: base.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
