"""Separate the h-count and gallows placement components of grouping reduction."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1404 as corpus

previous, base, archive = corpus.previous, corpus.base, corpus.archive
OUT = "results/E1405"
REG = "data/metadata/E1405_registration.json"
CAP = corpus.CAP
GALLOWS = "fkpt"
TRIPLE = re.compile(r"c[fkpt]h")


def components(word, audit):
    units = base.segment(word, audit)
    assert units is not None
    h = word.count("h")
    triples = len(TRIPLE.findall(word)) if audit else sum(len(u) == 3 for u in units)
    assert h + triples == len(word) - len(units)
    c = word.count("c")
    gallows = sum(word.count(x) for x in GALLOWS)
    assert 0 <= triples <= min(c, gallows) and c <= h
    return c, h, gallows, triples


def prepare(frame, old, audit):
    by_index = {r["source_index"]: r for r in frame}
    assert len(by_index) == len(frame) == len(old["records"])
    assert by_index.keys() == {r["source_index"] for r in old["records"]}
    events, records = [], []
    groups = defaultdict(list)
    group_labels = {}
    for r in old["records"]:
        line = by_index[r["source_index"]]
        identity = {k: r[k] for k in previous.matched.IDENTITY}
        assert all(line[k] == v for k, v in identity.items())
        row = identity | {k: r[k] for k in ("label", "status")}
        if "unsupported" in r:
            row["unsupported"] = r["unsupported"]
        records.append(row)
        if r["status"] != "ELIGIBLE":
            continue
        words = line["line"].split(" ")
        assert list(map(len, words)) == r["lengths"]
        scored = r.get("scores", [])
        assert [i for i, _, _ in scored] == [i for i, w in enumerate(words) if len(w) >= 2]
        group = r["group"]
        for i, _, _ in scored:
            word = words[i]
            c, h, gallows, triple = components(word, audit)
            assert h + triple == r["reductions"][i]
            row.setdefault("components", []).append([i, c, h, gallows, triple])
            groups[group].append((h, triple))
            group_labels[group] = r["label"]
            if c and gallows:
                events.append((row, i, (len(word), previous.role(i, len(words)), c, h, gallows), triple))
    ledgers = {g: dict(words=len(rows), h=sum(a for a, _ in rows), triple=sum(b for _, b in rows))
               for g, rows in sorted(groups.items())}
    assert ledgers.keys() == old["group_scores"].keys()
    for g, row in ledgers.items():
        assert row["words"] == old["group_scores"][g]["words"]
        assert row["h"] + row["triple"] == old["group_scores"][g]["totals"][2]
    means = {}
    for label in previous.model.LABELS:
        rows = [r for g, r in ledgers.items() if group_labels[g] == label]
        means[label] = {k: fsum(r[k]/r["words"] for r in rows)/len(rows) for k in ("h", "triple")}
        means[label]["reduction"] = fsum(means[label].values())
    means["A_minus_B"] = {k: means["A"][k] - means["B"][k] for k in means["A"]}
    return dict(records=records, component_ledgers=ledgers, component_means=means,
                support=readiness(events)), events


def readiness(events):
    cohorts = {}
    for label in previous.model.LABELS:
        rows = [r for r, _, _, _ in events if r["label"] == label]
        cohorts[label] = dict(words=len(rows), groups=len({r["group"] for r in rows}),
                              fitting=[sum(r["fold"] != f for r in rows) for f in range(5)])
    folds = sorted({r["fold"] for r, _, _, _ in events})
    positive = sum(d > 0 for _, _, _, d in events)
    zero = len(events) - positive
    passed = folds == list(range(5)) and min(zero, positive) >= 10
    passed = passed and all(r["words"] >= 30 and r["groups"] >= 8 and min(r["fitting"]) >= 20
                            for r in cohorts.values())
    return dict(cohorts=cohorts, folds=folds, zero=zero, positive=positive, passes=passed)


def probability(table, cell, triple, labels):
    totals, outcomes = table
    cap = min(cell[2], cell[4])
    assert 0 <= triple <= cap
    den = 2*sum(totals[label, cell] for label in labels) + cap + 1
    num = 2*sum(outcomes[(label, cell), triple] for label in labels) + 1
    assert 0 < num <= den
    return num, den


def score(data, events, audit, seed):
    groups = defaultdict(list)
    combined = previous.count(events) if audit else None
    for fold in range(5):
        table = previous.fitting(events, fold, audit, combined)
        for row, index, cell, triple in events:
            if row["fold"] != fold:
                continue
            label = row["label"]
            other = "B" if label == "A" else "A"
            own, common, swapped = [probability(table, cell, triple, labels)
                                    for labels in ((label,), previous.model.LABELS, (other,))]
            deltas = [previous.difference(own, rival, audit) for rival in (common, swapped)]
            groups[row["group"]].append(deltas)
            row.setdefault("placement_scores", []).append([index, *deltas])
    assert sum(map(len, groups.values())) == len(events)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([dict(group=g, glyphs=len(rows), gain_bits=fsum(r[i] for r in rows))
                             for g, rows in sorted(groups.items())], seed)["summary"]
                 for i, m in enumerate(previous.METRICS)}
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    old = read(f"results/E1403/{phase}.json.gz")
    assert old["outcome"] == "COHORT_GAIN"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[v] = prepare(frame, old["views"][v], audit)
    if not all(d["support"]["passes"] for d, _ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: d for v, (d, _) in prepared.items()})
    views = {v: score(d, e, audit, 1405000+i) for i, (v, (d, e)) in enumerate(prepared.items())}
    return dict(outcome=previous.model.decision([d["summaries"] for d in views.values()]), views=views)


def selfcheck(audit):
    assert components("shckhch", audit) == (2, 3, 1, 1)
    assert components("chksh", audit) == (1, 2, 1, 0)
    assert components("ckhsh", audit) == (1, 2, 1, 1)
    cell = (5, "FIRST", 1, 2, 1)
    events = [(dict(label=label, fold=fold, group=str(fold)), 0, cell, d)
              for label, fold, d in (("A", 0, 0), ("A", 1, 1), ("B", 1, 0))]
    assert not readiness(events)["passes"]
    table = previous.fitting(events, 0, audit, previous.count(events))
    assert probability(table, cell, 0, ("A",)) == (1, 4)
    for labels in (("A",), ("B",), previous.model.LABELS):
        assert sum(Fraction(*probability(table, cell, d, labels)) for d in range(2)) == 1
    identity = dict(source_index=1, locus="l", page="p", group="g", fold=0)
    peer = identity | dict(source_index=2, locus="l2", group="g2", fold=1)
    frame = [identity | dict(line="chksh ckht y"), peer | dict(line="shckhch y y")]
    old = dict(records=[identity | dict(status="ELIGIBLE", label="A", lengths=[5, 4, 1],
                                       reductions=[2, 2, 0], scores=[[0, 0, 0], [1, 0, 0]]),
                        peer | dict(status="ELIGIBLE", label="B", lengths=[7, 1, 1],
                                    reductions=[4, 0, 0], scores=[[0, 0, 0]])],
               group_scores={"g": dict(words=2, totals=[0, 0, 4]), "g2": dict(words=1, totals=[0, 0, 4])})
    data, events = prepare(frame, old, audit)
    assert len(events) == 3 and data["component_means"]["A"]["triple"] == .5


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == corpus.sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: component identity, joins, support and fold isolation verified")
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
            base.near(result, base.readgz(p), "gallows placement")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "component_means", "summaries") if k in d}
                     for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       views=summaries, outputs={output: base.sha(output)},
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
