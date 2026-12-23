"""Check shortening forecasts with a common off-fold fallback distribution."""
from collections import defaultdict
from fractions import Fraction
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1407 as parent

original, base, archive = parent.original, parent.base, parent.archive
OUT = "results/E1408"
REG = "data/metadata/E1408_registration.json"
CAP = parent.CAP
ALPHA = 8
METRICS = ("blind", "masked", "aware", "aware_other", "drop", "mask_drop", "cell_drop")


def sources():
    seals = [base.load(f"data/metadata/E{n}_exposure_and_closure.json") for n in (1403, 1407)]
    assert all(s["closed"] and s["auditor"]["status"] == "AUDIT_PASS" for s in seals)
    return {p: seals[0][p]["outputs"] | seals[1][p]["outputs"] for p in ("producer", "auditor")}


def normalized(weights, audit):
    total = sum(weights) if audit else fsum(weights)
    assert total > 0
    return [Fraction(w)/total if audit else w/total for w in weights]


def distributions(blind, aware, cell, labels, audit):
    length, position, c = cell
    upper = original.support_size(length)-1
    _, parent_counts = blind
    _, child_counts = aware
    full = range(upper+1)
    feasible = range(c, upper+1)
    prior = [2*sum(parent_counts[(l, (length, position)), d] for l in original.model.LABELS)+1 for d in full]
    full_prior = normalized(prior, audit)
    restricted_prior = normalized(prior[c:], audit)
    broad = [sum(parent_counts[(l, (length, position)), d] for l in labels) + ALPHA*full_prior[d] for d in full]
    narrow = [sum(child_counts[(l, cell), d] for l in labels) + ALPHA*restricted_prior[d-c] for d in feasible]
    return normalized(broad, audit), normalized(broad[c:], audit), normalized(narrow, audit)


def gain(own, rival, audit):
    if audit:
        ratio = own/rival
        return original.model.tied(log2(ratio.numerator)-log2(ratio.denominator))
    return original.model.tied(log2(own)-log2(rival))


def prepare(old, lengths):
    records, aware, blind = [], [], []
    by_index = {r["source_index"]: r for r in lengths["records"]}
    assert len(by_index) == len(old["records"]) == len(lengths["records"])
    for r in old["records"]:
        row = {k: r[k] for k in (*original.matched.IDENTITY, "status", "label")}
        prior = by_index[row["source_index"]]
        assert all(prior[k] == v for k, v in row.items())
        if "unsupported" in r:
            row["unsupported"] = r["unsupported"]
        records.append(row)
        words = r.get("words", [])
        assert [i for i, *_ in words] == [i for i, *_ in r.get("conditional", [])]
        if not words:
            continue
        assert r["status"] == "ELIGIBLE"
        k = prior["words"]
        assert k == len(prior["lengths"])
        for i, n, c, d, *_ in words:
            assert 0 <= i < k and 0 <= c <= d < original.support_size(n)
            assert n == prior["lengths"][i] and d == prior["reductions"][i]
            role = original.role(i, k)
            aware.append((row, i, (n, role, c), d))
            blind.append((row, i, (n, role), d))
    assert len(aware) == old["support"]["scored_words"]
    assert len({r["source_index"] for r in records}) == len(records)
    return dict(records=records, support=old["support"]), blind, aware


def score(data, blind, aware, audit, seed):
    groups = defaultdict(list)
    totals = [original.count(e) if audit else None for e in (blind, aware)]
    for fold in range(5):
        broad, narrow = [original.fitting(e, fold, audit, t) for e, t in zip((blind, aware), totals, strict=True)]
        cache = {}
        for row, i, cell, d in aware:
            if row["fold"] != fold:
                continue
            label = row["label"]
            other = "B" if label == "A" else "A"
            if cell not in cache:
                cache[cell] = {labels: distributions(broad, narrow, cell, labels, audit)
                               for labels in (("A",), ("B",), original.model.LABELS)}
            c = cell[-1]
            own, common, swapped = [cache[cell][labels] for labels in ((label,), original.model.LABELS, (other,))]
            a, b, h = [gain(own[j][ix], common[j][ix], audit) for j, ix in enumerate((d, d-c, d-c))]
            other_gain = gain(own[2][d-c], swapped[2][d-c], audit)
            values = (a, b, h, other_gain, a-h, a-b, b-h)
            assert abs(values[4]-values[5]-values[6]) < 1e-12
            groups[row["group"]].append(values)
            row.setdefault("scores", []).append([i, *values[:4]])
    assert sum(map(len, groups.values())) == len(aware)
    ledgers = {g: dict(words=len(rows), totals=[fsum(r[i] for r in rows) for i in range(len(METRICS))])
               for g, rows in sorted(groups.items())}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = {m: sampler([dict(group=g, glyphs=r["words"], gain_bits=r["totals"][i])
                           for g, r in ledgers.items()], seed)["summary"]
               for i, m in enumerate(METRICS)}
    assert abs(summary["drop"]["mean"]-summary["mask_drop"]["mean"]-summary["cell_drop"]["mean"]) < 1e-12
    return data | dict(summaries=summary, group_scores=ledgers)


def evaluate(read, phase, audit):
    old = read(f"results/E1407/{phase}.json.gz")
    lengths = read(f"results/E1403/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED" and old["joint_drop"] and lengths["outcome"] == "COHORT_GAIN"
    views = {v: score(*prepare(old["views"][v], lengths["views"][v]), audit, 1408000+i)
             for i, v in enumerate(base.VIEWS)}
    summaries = [v["summaries"] for v in views.values()]
    decision = original.model.decision([dict(own_common=s["aware"], own_other=s["aware_other"]) for s in summaries])
    drop = all(s["drop"]["mean"] > .01 and s["drop"]["low"] > 0 for s in summaries)
    return dict(outcome=decision, joint_drop=drop, views=views)


def selfcheck(audit):
    cell = (4, "FIRST", 1)
    row = dict(source_index=1, locus="l", page="p", group="g", fold=0, status="ELIGIBLE", label="A")
    old = dict(records=[row | dict(words=[[0, 4, 1, 1, 0, 0]], conditional=[[0, 0, 0]])],
               support=dict(scored_words=1))
    lengths = dict(records=[row | dict(words=3, lengths=[4, 1, 1], reductions=[1, 0, 0])])
    data, blind, aware = prepare(old, lengths)
    peer = row | dict(label="B", fold=1)
    broad_rows = blind + [(peer, 0, cell[:2], 0), (peer, 0, cell[:2], 2)]
    narrow_rows = aware + [(peer, 0, cell, 2)]
    broad = original.fitting(broad_rows, 0, audit, original.count(broad_rows))
    narrow = original.fitting(narrow_rows, 0, audit, original.count(narrow_rows))
    fitted = distributions(broad, narrow, cell, ("A",), audit)
    assert all(abs(float(sum(row))-1) < 1e-12 for row in fitted)
    assert broad[0]["A", cell[:2]] == 0 and narrow[0]["A", cell] == 0
    assert abs(float(fitted[1][0]-fitted[2][0])) < 1e-12
    result = score(data, blind, aware, audit, 1)
    assert result["summaries"]["drop"]["mean"] == 0


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: common fallback, masked mass, fold isolation and score contrasts verified")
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
            base.near(result, base.readgz(p), "shared shortening backoff")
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
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
