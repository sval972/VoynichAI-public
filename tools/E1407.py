"""Compare fixed-c shortening forecasts to the frozen E1403 scores."""
from collections import defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1403 as original

base, archive = original.base, original.archive
OUT = "results/E1407"
REG = "data/metadata/E1407_registration.json"
CAP = original.CAP
METRICS = (*original.METRICS, "drop")


def sources():
    seals = [base.load(f"data/metadata/E{n}_exposure_and_closure.json") for n in (1403, 1405)]
    assert all(s["closed"] and s["auditor"]["status"] == "AUDIT_PASS" for s in seals)
    return {phase: seals[0][phase]["outputs"] | seals[1][phase]["outputs"]
            for phase in ("producer", "auditor")}


def probability(table, cell, outcome, labels):
    totals, outcomes = table
    length, _, c = cell
    upper = original.support_size(length)-1
    assert 0 <= c <= outcome <= upper
    den = 2*sum(totals[label, cell] for label in labels) + upper-c+1
    num = 2*sum(outcomes[(label, cell), outcome] for label in labels) + 1
    assert 0 < num <= den
    return num, den


def prepare(old, component, audit):
    records, events, frozen = [], [], defaultdict(list)
    if audit:
        lines = zip(*(sorted(x["records"], key=lambda r: r["source_index"])
                      for x in (old, component)), strict=True)
    else:
        rows = {r["source_index"]: r for r in component["records"]}
        assert len(rows) == len(old["records"]) == len(component["records"])
        lines = ((r, rows[r["source_index"]]) for r in old["records"])
    for r, c_row in lines:
        identity = {k: r[k] for k in (*original.matched.IDENTITY, "status", "label")}
        assert all(c_row[k] == v for k, v in identity.items())
        row = identity.copy()
        if "unsupported" in r:
            assert r["unsupported"] == c_row["unsupported"]
            row["unsupported"] = r["unsupported"]
        records.append(row)
        scores, parts = r.get("scores", []), c_row.get("components", [])
        for (i, a, b), (j, c, h, _, triple) in zip(scores, parts, strict=True):
            assert i == j
            length = r["lengths"][i]
            reduction = r["reductions"][i]
            assert 0 <= c <= h <= reduction == h+triple <= original.support_size(length)-1
            cell = (length, original.role(i, r["words"]), c)
            events.append((row, i, cell, reduction))
            row.setdefault("words", []).append([i, length, c, reduction, a, b])
            frozen[row["group"]].append((a, b, reduction))
    ledgers = {g: dict(words=len(rows), totals=[fsum(x[i] for x in rows) for i in range(3)])
               for g, rows in sorted(frozen.items())}
    base.near(ledgers, old["group_scores"], "frozen baseline groups")
    assert old["passes"]
    support = dict(line_support=old["support"], word_support=old["word_support"],
                   scored_words=len(events), deterministic=sum(c == original.support_size(n)-1
                       for _, _, (n, _, c), _ in events))
    return dict(records=records, support=support), events


def score(data, events, audit, seed):
    groups = defaultdict(list)
    frozen = {(r["source_index"], i): a for r in data["records"]
              for i, _, _, _, a, _ in r.get("words", [])}
    combined = original.count(events) if audit else None
    for fold in range(5):
        table = original.fitting(events, fold, audit, combined)
        for row, index, cell, reduction in events:
            if row["fold"] != fold:
                continue
            label = row["label"]
            other = "B" if label == "A" else "A"
            own, common, swapped = [probability(table, cell, reduction, labels)
                                    for labels in ((label,), original.model.LABELS, (other,))]
            a, b = [original.difference(own, rival, audit) for rival in (common, swapped)]
            row.setdefault("conditional", []).append([index, a, b])
            drop = frozen[row["source_index"], index] - a
            groups[row["group"]].append((a, b, drop))
    assert sum(map(len, groups.values())) == len(events)
    ledgers = {g: dict(words=len(rows), totals=[fsum(r[i] for r in rows) for i in range(len(METRICS))])
               for g, rows in sorted(groups.items())}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([dict(group=g, glyphs=r["words"], gain_bits=r["totals"][i])
                             for g, r in ledgers.items()], seed)["summary"]
                 for i, m in enumerate(METRICS)}
    return data | dict(summaries=summaries, group_scores=ledgers)


def evaluate(read, phase, audit):
    old = read(f"results/E1403/{phase}.json.gz")
    components = read(f"results/E1405/{phase}.json.gz")
    assert old["outcome"] == "COHORT_GAIN" and components["outcome"] == "UNRESOLVED"
    views = {}
    for i, v in enumerate(base.VIEWS):
        original_view = old["views"][v]
        data, events = prepare(original_view, components["views"][v], audit)
        result = score(data, events, audit, 1407000+i)
        summary = result["summaries"]
        assert abs(summary["own_common"]["mean"] + summary["drop"]["mean"]
                   - original_view["summaries"]["own_common"]["mean"]) < 1e-10
        views[v] = result
    stats = [d["summaries"] for d in views.values()]
    return dict(outcome=original.model.decision(stats),
                joint_drop=all(s["drop"]["mean"] > .01 and s["drop"]["low"] > 0 for s in stats), views=views)


def selfcheck(audit):
    cell = (3, "FIRST", 1)
    events = [(dict(label=l, fold=f), 0, cell, d)
              for l, f, d in (("A", 0, 1), ("A", 1, 2), ("B", 1, 1))]
    table = original.fitting(events, 0, audit, original.count(events))
    assert probability(table, cell, 1, ("A",)) == (1, 4)
    for labels in (("A",), ("B",), original.model.LABELS):
        assert sum(Fraction(*probability(table, cell, d, labels)) for d in (1, 2)) == 1
    assert probability(table, (2, "FIRST", 1), 1, ("B",)) == (1, 1)
    row = dict(source_index=1, locus="l", page="p", group="g", fold=0, status="ELIGIBLE", label="A")
    old = dict(records=[row | dict(lengths=[3, 1, 1], reductions=[2, 0, 0], words=3, scores=[[0, .25, .5]])],
               passes=True, support={}, word_support={}, group_scores={"g": dict(words=1, totals=[.25, .5, 2.])})
    data, events = prepare(old, dict(records=[row | dict(components=[[0, 1, 1, 1, 1]])]), audit)
    result = score(data, events, audit, 1)
    assert result["summaries"]["drop"]["mean"] == .25


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: joins, support, mass and paired score drop verified")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path, digest=allowed[path])) + "\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))

            result = evaluate(read, phase, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "fixed-c shortening")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "summaries")} for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       joint_drop=result["joint_drop"], views=summaries, outputs={output: base.sha(output)},
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']} joint_drop={receipt['joint_drop']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
