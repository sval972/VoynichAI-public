"""Test a pooled terminal prior at unchanged total smoothing mass."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1414 as previous

memory, base, archive = previous.memory, previous.base, previous.archive
OUT = "results/E1415"
REG = "data/metadata/E1415_registration.json"
CAP = previous.CAP
METRICS = ("backoff_base", *previous.METRICS, "side_drop", "nonlocal_drop")


def sources():
    seal = base.load("data/metadata/E1414_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p: memory.previous.sources() | seal[p]["outputs"] for p in ("producer", "auditor")}


def short(address):
    length, glyphs = address
    return length, glyphs[-1]


def parent(events, table, fold, audit):
    if audit:
        totals, outcomes = Counter(), Counter()
        for address, n in table[0].items():
            totals[short(address)] += n
        for (address, glyph), n in table[1].items():
            outcomes[short(address), glyph] += n
        return totals, outcomes
    shortened = ((row, i, short(a), p, g) for row, i, a, p, g in events if row["fold"] != fold)
    return memory.counts(shortened)


def probabilities(table, broad, address, emission, local, remote, alphabet, audit):
    totals, counts = table
    marginal_totals, marginal_counts = broad
    a = len(alphabet)
    key = short(address)
    ratio = Fraction if audit else lambda n, d: n/d
    common_prior = ratio(2*marginal_counts[key, emission]+1, 2*marginal_totals[key]+a)
    b = (2*counts[address, emission]+a*common_prior)/(2*totals[address]+a)
    if not local:
        return b, b, b
    return b, *((7*b+ratio(d[emission], d.total()))/8 for d in (local, remote))


def prepare(frame, view, old, audit):
    data, events, panel = previous.prepare(frame, view, audit)
    assert data["support"] == old["support"] and data["support"]["passes"]
    by_index = {r["source_index"]: r for r in old["records"]}
    assert len(by_index) == len(data["records"])
    frozen = {}
    for r in data["records"]:
        previous_row = by_index[r["source_index"]]
        assert r == {k: v for k, v in previous_row.items() if k != "scores"}
        for index, *scores in previous_row.get("scores", []):
            frozen[r["source_index"], index] = scores
    assert len(frozen) == len(events)
    return data, events, panel, frozen


def score(data, events, panel, frozen, audit, seed):
    groups = defaultdict(list)
    combined = memory.counts(events) if audit else None
    for fold in range(5):
        table = memory.fitting(events, fold, combined, audit)
        broad = parent(events, table, fold, audit)
        for (row, i, address, _, emission), local, remote in panel:
            if row["fold"] != fold:
                continue
            old_b, old_s, old_n = previous.probabilities(table, address, emission, local, remote, base.ALPHABET, audit)
            b, s, n = probabilities(table, broad, address, emission, local, remote, base.ALPHABET, audit)

            def diff(x, y):
                return memory.previous.log_ratio(x, y, audit)

            old = [diff(x, y) for x, y in ((old_s,old_b), (old_n,old_b), (old_s,old_n))]
            base.near(old, frozen[row["source_index"], i], "old word-level donor scores")
            new = [diff(b,old_b), diff(s,b), diff(n,b), diff(s,n)]
            assert abs(new[1]-new[2]-new[3]) < 1e-12
            gains = [*new, old[0]-new[1], old[1]-new[2]]
            row.setdefault("scores", []).append([i, *gains])
            groups[row["group"]].append(gains)
    assert sum(map(len, groups.values())) == len(events)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([dict(group=g, glyphs=len(rows), gain_bits=fsum(r[i] for r in rows))
                             for g, rows in sorted(groups.items())], seed)["summary"]
                 for i, m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    old = read(f"results/E1414/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, v in enumerate(base.VIEWS):
        frame = read(memory.previous.corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[v] = score(*prepare(frame, v, old["views"][v], audit), audit, 1415000+i)
        new = views[v]["summaries"]
        for m, drop in (("side_base", "side_drop"), ("nonlocal_base", "nonlocal_drop")):
            assert abs(new[m]["mean"]+new[drop]["mean"]-old["views"][v]["summaries"][m]["mean"]) < 1e-10
    stats = [d["summaries"] for d in views.values()]
    common = all(s[k]["mean"] > .01 and s[k]["low"] > 0 for s in stats
                 for k in ("backoff_base", "side_drop", "nonlocal_drop"))
    return dict(outcome=previous.decision(stats), common_contribution=common, views=views)


def selfcheck(audit):
    a, b = (4, "ab"), (4, "cb")
    events = [(dict(fold=f), 0, address, "owned", emission)
              for f, address, emission in ((0, a, "e"), (1, a, "e"), (1, b, "f"), (1, b, "f"))]
    table = memory.fitting(events, 0, memory.counts(events), audit)
    broad = parent(events, table, 0, audit)
    assert table[0][a] == 1 and broad[0][short(a)] == 3
    local, remote = Counter({"e": 1}), Counter({"f": 1})
    rows = [probabilities(table, broad, a, ch, local, remote, "ef", audit) for ch in "ef"]
    assert all(abs(float(sum(p))-1) < 1e-12 for p in zip(*rows, strict=True))
    assert abs(float(rows[0][0])-11/16) < 1e-12
    fallback = probabilities(table, broad, a, "f", Counter(), Counter(), "ef", audit)
    assert fallback[0] == fallback[1] == fallback[2]


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: same prior mass, fold isolation, fallback and normalization verified")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path,digest=allowed[path])) + "\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))

            result = evaluate(read, phase, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "terminal common backoff")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "summaries")} for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       common_contribution=result["common_contribution"], views=summaries,
                       outputs={output: base.sha(output)}, sources_consumed=consumed,
                       seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']} common={receipt['common_contribution']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
