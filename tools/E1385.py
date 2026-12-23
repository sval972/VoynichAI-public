"""Measure adjacency of literal substitution relatives at fixed line junctions."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1264 as order

base, archive = order.base, order.opened.archive
OUT = "results/E1385"
REG = "data/metadata/E1385_registration.json"


def relation(a, b, audit):
    if len(a) != len(b):
        return False
    if audit:
        i = next((i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y), len(a))
        return i < len(a) and a[i+1:] == b[i+1:]
    return sum(x != y for x, y in zip(a, b, strict=True)) == 1


def adjacency(words, audit):
    tail = ["".join(w) for w in words[1:]]
    return sum(relation(a, b, audit) for a, b in zip(tail, tail[1:]))


def line_counts(words, audit):
    size, forms = order.alternatives(words, audit)
    if not forms:
        return dict(candidates=size, status="OVER_CAP")
    if size == 1:
        return dict(candidates=size, status="SINGLETON")
    histogram = Counter(adjacency(form, audit) for form in forms)
    observed = adjacency(words, audit)
    expected = F(sum(k*n for k, n in histogram.items()), size)
    assert sum(histogram.values()) == size and histogram[observed] > 0
    return dict(candidates=size, status="MUTABLE", pairs=max(0, len(words)-2), observed=observed,
                expected=str(expected), histogram={str(k): n for k, n in sorted(histogram.items())})


def prepare(frame, audit, budget):
    lines, excluded = order.project(frame, audit)
    ledger = []
    for row in lines:
        budget()
        identity = {k: row[k] for k in ("group", "fold", "source_index", "page", "locus")}
        ledger.append(identity | line_counts(row["words"], audit))
    assert len({r["source_index"] for r in ledger+excluded}) == len(frame)
    mutable = [r for r in ledger if r["status"] == "MUTABLE"]
    varying = [r for r in mutable if len(r["histogram"]) > 1]
    groups = len({r["group"] for r in mutable})
    varying_groups = len({r["group"] for r in varying})
    support = dict(lines=len(lines), excluded=len(excluded), mutable=len(mutable), groups=groups,
                   varying=len(varying), varying_groups=varying_groups, pairs=sum(r["pairs"] for r in mutable),
                   over_cap=sum(r["status"] == "OVER_CAP" for r in ledger),
                   passes=len(mutable) >= 30 and groups >= 8 and len(varying) >= 15 and varying_groups >= 6)
    return dict(support=support, ledger=ledger, exclusions=excluded)


def score(ledger, audit, seed):
    groups = defaultdict(lambda: [0, 0, F()])
    for r in ledger:
        if r["status"] == "MUTABLE":
            total = groups[r["group"]]
            total[0] += r["pairs"]
            total[1] += r["observed"]
            total[2] += F(r["expected"])
    sampler = base.reference_bootstrap if audit else base.bootstrap
    rows = [dict(group=g, glyphs=n, gain_bits=float(1000*(obs-exp)))
            for g, (n, obs, exp) in sorted(groups.items())]
    return sampler(rows, seed)["summary"]


def evaluate(read, audit, budget):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for v in base.VIEWS:
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[v] = prepare(frame, audit, budget)
        expected = (670, 145, 25) if v == "ZL_EVA" else (1467, 324, 35)
        assert tuple(views[v]["support"][k] for k in ("lines", "mutable", "groups")) == expected
    if not all(view["support"]["passes"] for view in views.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views=views, summaries={})
    summaries = {v: score(view["ledger"], audit, 1385000+i) for i, (v, view) in enumerate(views.items())}
    outcome = "UNRESOLVED"
    if all(s["mean"] > 5 and s["low"] > 0 for s in summaries.values()):
        outcome = "ATTRACTION"
    elif all(s["mean"] < -5 and s["high"] < 0 for s in summaries.values()):
        outcome = "AVOIDANCE"
    elif all(s["low"] >= -5 and s["high"] <= 5 for s in summaries.values()):
        outcome = "SMALL_RESIDUAL"
    return dict(outcome=outcome, views=views, summaries=summaries)


def selfcheck(audit):
    words = tuple(map(tuple, ("e", "aoa", "aea", "at", "aoa", "y")))
    row = line_counts(words, audit)
    assert row == dict(candidates=3, status="MUTABLE", pairs=4, observed=1,
                       expected="2/3", histogram={"0": 1, "1": 2})
    assert line_counts(tuple(map(tuple, ("e", "aoa", "aea", "y"))), audit)["histogram"] == {"1": 2}
    assert line_counts(tuple(map(tuple, ("e", "aoa", "y"))), audit)["status"] == "SINGLETON"
    assert relation("chao", "shao", audit) and not relation("chao", "chao", audit)
    assert not relation("chao", "cha", audit) and not relation("chao", "shae", audit)
    base.near(row, json.loads(json.dumps(row)), "serialized fixture")


def main(audit, preflight):
    selfcheck(audit)
    reg = base.load(REG)
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"]
    assert allowed == base.SOURCES and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: substitution, repeated-word histograms and serialization passed")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []

    def budget():
        assert time.monotonic()-start < 90

    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p, digest=allowed[p])) + "\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p, allowed[p], cap=4*1024**2))

            result = evaluate(read, audit, budget)
        assert set(consumed) == set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "fixed junction substitution adjacency")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < 4*1024**2
        base.write(output, result, True)
        budget()
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       support={v: data["support"] for v, data in result["views"].items()},
                       summaries=result["summaries"], outputs={output: base.sha(output)},
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
