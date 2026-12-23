"""Partition frozen grouping-reduction scores by off-fold spelling novelty."""
from collections import Counter, defaultdict
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1393 as novelty, E1403 as previous

base, archive = previous.base, previous.archive
OUT = "results/E1404"
REG = "data/metadata/E1404_registration.json"
CAP = previous.CAP
CLASSES = ("unfamiliar", "familiar")


def sources():
    old = base.load("data/metadata/E1403_exposure_and_closure.json")
    assert old["closed"] and old["auditor"]["status"] == "AUDIT_PASS"
    known = base.load("data/metadata/E1393_registration.json")["sources"]
    frames = {p: known[p] for p in (frame_path(v) for v in base.VIEWS)}
    return {phase: frames | old[phase]["outputs"] for phase in ("producer", "auditor")}


def frame_path(view):
    return f"results/E1165/v1/{view}/frame.json.gz"


def prepare(frame, old, audit):
    vocabulary = novelty.vocabularies([(r["fold"], r["line"].split(" ")) for r in frame], audit)
    by_index = {r["source_index"]: r for r in frame}
    assert len(by_index) == len(frame) == len(old["records"])
    assert by_index.keys() == {r["source_index"] for r in old["records"]}
    groups = {k: defaultdict(list) for k in CLASSES}
    cohort_words = Counter()
    cohort_groups = defaultdict(set)
    novel_folds = set()
    records = []
    for r in old["records"]:
        identity = {k: r[k] for k in previous.matched.IDENTITY}
        line = by_index[r["source_index"]]
        assert all(line[k] == v for k, v in identity.items())
        record = identity | {k: r[k] for k in ("label", "status")}
        if "unsupported" in r:
            record["unsupported"] = r["unsupported"]
        records.append(record)
        if r["status"] != "ELIGIBLE":
            assert "scores" not in r
            continue
        words = line["line"].split(" ")
        assert list(map(len, words)) == r["lengths"]
        scores = r.get("scores", [])
        assert [i for i, _, _ in scores] == [i for i, w in enumerate(words) if len(w) >= 2]
        unfamiliar = []
        for i, a, b in scores:
            fold, group, label = r["fold"], r["group"], r["label"]
            kind = "familiar"
            if words[i] not in vocabulary[fold]:
                kind = "unfamiliar"
                unfamiliar.append(i)
                cohort_words[label] += 1
                cohort_groups[label].add(group)
                novel_folds.add(fold)
            groups[kind][group].append((a, b, r["reductions"][i]))
        record.update(scored_words=len(scores), unfamiliar_indices=unfamiliar)
    support = {k: dict(groups=len(rows), words=sum(map(len, rows.values()))) for k, rows in groups.items()}
    cohorts = {l: dict(words=cohort_words[l], groups=len(cohort_groups[l])) for l in previous.model.LABELS}
    novel = support["unfamiliar"]
    passed = novel["words"] >= 300 and novel["groups"] >= 10 and len(novel_folds) >= 4
    passed = passed and all(d["words"] >= 50 and d["groups"] >= 4 for d in cohorts.values())
    return dict(records=records, support=support | dict(cohorts=cohorts, folds=sorted(novel_folds), passes=passed)), groups


def summarize(data, groups, old, audit, seed):
    def ledger(rows):
        return dict(words=len(rows), totals=[fsum(row[i] for row in rows) for i in range(3)])

    combined = {g: groups["unfamiliar"].get(g, []) + groups["familiar"].get(g, [])
                for g in sorted(set(groups["unfamiliar"]) | set(groups["familiar"]))}
    ledgers = {k: {g: ledger(r) for g, r in sorted(rows.items())}
               for k, rows in (groups | dict(all=combined)).items()}
    base.near(ledgers["all"], old["group_scores"], "frozen group partition")
    for g, row in ledgers["all"].items():
        parts = [ledgers[k][g] for k in CLASSES if g in ledgers[k]]
        assert sum(r["words"] for r in parts) == row["words"]
        for i, total in enumerate(row["totals"]):
            assert abs(fsum(r["totals"][i] for r in parts) - total) < 1e-9
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {k: {m: sampler([dict(group=g, glyphs=r["words"], gain_bits=r["totals"][i])
                                 for g, r in rows.items()], seed)["summary"]
                     for i, m in enumerate(previous.METRICS)}
                 for k, rows in ledgers.items() if rows}
    for m in previous.METRICS:
        for stat in ("mean", "pooled"):
            assert abs(summaries["all"][m][stat] - old["summaries"][m][stat]) < 1e-10
    return data | dict(group_scores=ledgers, summaries=summaries)


def evaluate(read, phase, audit):
    frozen = read(f"results/E1403/{phase}.json.gz")
    assert frozen["outcome"] == "COHORT_GAIN"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[v] = prepare(frame, frozen["views"][v], audit)
    if not all(d["support"]["passes"] for d, _ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: d for v, (d, _) in prepared.items()})
    views = {v: summarize(d, g, frozen["views"][v], audit, 1404000+i)
             for i, (v, (d, g)) in enumerate(prepared.items())}
    return dict(outcome=previous.model.decision([d["summaries"]["unfamiliar"] for d in views.values()]), views=views)


def selfcheck(audit):
    rows = [dict(source_index=i, locus=f"l{i}", page=f"p{i}", group=f"g{i}", fold=i, line=line)
            for i, line in enumerate(("aa bb cc", "x aa y"))]
    records = [{k: r[k] for k in previous.matched.IDENTITY} for r in rows]
    records[0].update(status="ELIGIBLE", label="A", lengths=[2, 2, 2], reductions=[0, 1, 0],
                      scores=[[0, .5, 1.], [1, .5, 1.], [2, .5, 1.]])
    records[1].update(status="UNKNOWN_OR_MIXED", label=None)
    old = dict(records=records, group_scores={"g0": dict(words=3, totals=[1.5, 3., 1.])},
               summaries={m: dict(mean=x, pooled=x) for m, x in zip(previous.METRICS, (.5, 1.))})
    data, groups = prepare(rows, old, audit)
    assert data["records"][0]["unfamiliar_indices"] == [1, 2]
    assert "unfamiliar_indices" not in data["records"][1]
    result = summarize(data, groups, old, audit, 1)
    assert result["group_scores"]["familiar"]["g0"]["words"] == 1


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: off-fold vocabulary, joins and score additivity verified")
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
            base.near(result, base.readgz(p), "novel grouping reduction")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "summaries") if k in d}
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
