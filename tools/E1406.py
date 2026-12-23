"""Test optional sh formation under the fixed grouped EVA parser."""
from collections import defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1405 as parent

base, archive, prior, corpus = parent.base, parent.archive, parent.previous, parent.corpus
OUT = "results/E1406"
REG = "data/metadata/E1406_registration.json"
CAP = parent.CAP


def sources():
    seal = base.load("data/metadata/E1405_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    frames = {p: h for p, h in corpus.sources()["producer"].items() if p.startswith("results/E1165/")}
    return {phase: frames | seal[phase]["outputs"] for phase in ("producer", "auditor")}


def observed(word, c, h, audit):
    s = word.count("s")
    if audit:
        sh = word.count("sh")
    else:
        units = base.segment(word)
        assert units is not None
        sh = units.count("sh")
    cap = min(s, len(word)-2*c-s)
    assert c == word.count("c") and h == word.count("h")
    assert h == c + sh and 0 <= sh <= cap
    return s, sh, cap


def prepare(frame, old, audit):
    index = {r["source_index"]: r for r in frame}
    assert len(index) == len(frame) == len(old["records"])
    assert index.keys() == {r["source_index"] for r in old["records"]}
    events, records, groups, labels = [], [], defaultdict(list), {}
    for r in old["records"]:
        identity = {k: r[k] for k in prior.matched.IDENTITY}
        line = index[r["source_index"]]
        assert all(line[k] == v for k, v in identity.items())
        row = identity | {k: r[k] for k in ("status", "label")}
        records.append(row)
        if "unsupported" in r:
            row["unsupported"] = r["unsupported"]
        if r["status"] != "ELIGIBLE":
            continue
        words = line["line"].split(" ")
        components = r.get("components", [])
        assert [i for i, *_ in components] == [i for i, w in enumerate(words) if len(w) >= 2]
        g = row["group"]
        labels[g] = row["label"]
        for i, c, h, _, _ in components:
            word = words[i]
            s, sh, cap = observed(word, c, h, audit)
            row.setdefault("counts", []).append([i, c, s, sh])
            groups[g].append((c, sh))
            if cap:
                cell = (len(word), prior.role(i, len(words)), c, s, cap)
                events.append((row, i, cell, sh))
    ledgers = {g: dict(words=len(rows), c=sum(x[0] for x in rows), sh=sum(x[1] for x in rows))
               for g, rows in sorted(groups.items())}
    assert ledgers.keys() == old["component_ledgers"].keys()
    for g, row in ledgers.items():
        assert row["words"] == old["component_ledgers"][g]["words"]
        assert row["c"] + row["sh"] == old["component_ledgers"][g]["h"]
    means = {}
    for label in prior.model.LABELS:
        rows = [r for g, r in ledgers.items() if labels[g] == label]
        means[label] = {k: fsum(r[k]/r["words"] for r in rows)/len(rows) for k in ("c", "sh")}
        means[label]["h"] = fsum(means[label].values())
        assert abs(means[label]["h"] - old["component_means"][label]["h"]) < 1e-12
    means["A_minus_B"] = {k: means["A"][k] - means["B"][k] for k in means["A"]}
    return dict(records=records, component_ledgers=ledgers, component_means=means,
                support=parent.readiness(events)), events


def probability(table, cell, count, labels):
    totals, outcomes = table
    assert 0 <= count <= cell[-1]
    numerator = 2*sum(outcomes[(label, cell), count] for label in labels) + 1
    denominator = 2*sum(totals[label, cell] for label in labels) + cell[-1] + 1
    return numerator, denominator


def score(data, events, audit, seed):
    groups = defaultdict(list)
    combined = prior.count(events) if audit else None
    for fold in range(5):
        table = prior.fitting(events, fold, audit, combined)
        for row, index, cell, sh in events:
            if row["fold"] != fold:
                continue
            label = row["label"]
            other = "B" if label == "A" else "A"
            own, common, swapped = [probability(table, cell, sh, labels)
                                    for labels in ((label,), prior.model.LABELS, (other,))]
            deltas = [prior.difference(own, rival, audit) for rival in (common, swapped)]
            groups[row["group"]].append(deltas)
            row.setdefault("placement_scores", []).append([index, *deltas])
    assert sum(map(len, groups.values())) == len(events)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([dict(group=g, glyphs=len(rows), gain_bits=fsum(r[i] for r in rows))
                             for g, rows in sorted(groups.items())], seed)["summary"]
                 for i, m in enumerate(prior.METRICS)}
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    old = read(f"results/E1405/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[v] = prepare(frame, old["views"][v], audit)
    if not all(d["support"]["passes"] for d, _ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: d for v, (d, _) in prepared.items()})
    views = {v: score(d, e, audit, 1406000+i) for i, (v, (d, e)) in enumerate(prepared.items())}
    return dict(outcome=prior.model.decision([d["summaries"] for d in views.values()]), views=views)


def selfcheck(audit):
    assert observed("chsh", 1, 2, audit) == (1, 1, 1)
    assert observed("chso", 1, 1, audit) == (1, 0, 1)
    assert observed("chs", 1, 1, audit) == (1, 0, 0)
    cell = (4, "FIRST", 1, 1, 1)
    events = [(dict(label=label, fold=fold, group=str(fold)), 0, cell, d)
              for label, fold, d in (("A", 0, 0), ("A", 1, 1), ("B", 1, 0))]
    table = prior.fitting(events, 0, audit, prior.count(events))
    assert probability(table, cell, 0, ("A",)) == (1, 4)
    for labels in (("A",), ("B",), prior.model.LABELS):
        assert sum(Fraction(*probability(table, cell, d, labels)) for d in range(2)) == 1
    identity = dict(source_index=1, locus="l", page="p", group="g", fold=0)
    peer = identity | dict(source_index=2, locus="l2", group="g2", fold=1)
    frame = [identity | dict(line="chsh y y"), peer | dict(line="chso y y")]
    old = dict(records=[identity | dict(status="ELIGIBLE", label="A", components=[[0, 1, 2, 0, 0]]),
                        peer | dict(status="ELIGIBLE", label="B", components=[[0, 1, 1, 0, 0]])],
               component_ledgers={"g": dict(words=1, h=2), "g2": dict(words=1, h=1)},
               component_means={"A": dict(h=2), "B": dict(h=1)})
    data, events = prepare(frame, old, audit)
    assert [d for _, _, _, d in events] == [1, 0]
    assert data["component_means"]["A_minus_B"] == dict(c=0, sh=1, h=1)


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: h decomposition, joins, support and mass verified")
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
            base.near(result, base.readgz(p), "sh placement")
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
