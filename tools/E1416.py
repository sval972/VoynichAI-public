"""Compare two remote line-opening cues beyond the immediate TRAIN junction."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1411 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1416"
REG = "data/metadata/E1416_registration.json"
CAP = prior.CAP
METRICS = ("first_base", "second_base", "first_second")


def prepare(frame):
    records, events = [], []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        words = line["line"].split(" ")
        cues = tuple(w.endswith("y") for w in words[:2])
        half = max(0, len(words)-4)//2
        for i in range(3, len(words)-1):
            cell = (words[i-1][-1], len(words[i]), i-3 >= half)
            q = words[i].startswith("q")
            row.setdefault("targets", []).append([i, *cues, q])
            events.append((row, i, cell, cues, q))
    return dict(records=records), events


def count(events):
    totals, positives = Counter(), Counter()
    for _, _, cell, cues, q in events:
        keys = [cell, (cell, 0, cues[0]), (cell, 1, cues[1])]
        totals.update(keys)
        if q:
            positives.update(keys)
    return totals, positives


def tables(events, audit):
    full = count(events) if audit else None
    fitted = {}
    for fold in range(5):
        if audit:
            held = count(e for e in events if e[0]["fold"] == fold)
            fitted[fold] = tuple(all_rows-query for all_rows, query in zip(full, held, strict=True))
        else:
            fitted[fold] = count(e for e in events if e[0]["fold"] != fold)
    return fitted


def support(data, events, fitted):
    informative = []
    for r, _, cell, _, _ in events:
        n = fitted[r["fold"]][0]
        if all(n[cell, j, v] >= 5 for j in (0, 1) for v in (False, True)):
            informative.append(r)
    groups = {r["group"] for r in informative}
    return dict(lines=len(data["records"]), targets=len(events), informative=len(informative),
                groups=len(groups), passes=len(informative) >= 300 and len(groups) >= 15)


def probabilities(table, cell, cues, q, audit):
    totals, positives = table
    ratio = Fraction if audit else lambda n, d: n/d
    b = ratio(2*positives[cell]+1, 2*totals[cell]+2)
    p = [b]
    for j, cue in enumerate(cues):
        key = (cell, j, cue)
        p.append((positives[key]+8*b)/(totals[key]+8))
    return p if q else [1-x for x in p]


def group_total(values):
    value = fsum(values)
    return 0. if abs(value) <= len(values)*1e-12 else value


def score(data, events, fitted, audit, seed):
    groups = defaultdict(list)
    for row, index, cell, cues, q in events:
        b, f, s = probabilities(fitted[row["fold"]], cell, cues, q, audit)
        gains = [prior.log_ratio(a, z, audit) for a, z in ((f,b), (s,b), (f,s))]
        assert abs(gains[0]-gains[1]-gains[2]) < 1e-12
        row.setdefault("scores", []).append([index, *gains])
        groups[row["group"]].append(gains)
    assert sum(map(len, groups.values())) == len(events)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([dict(group=g, glyphs=len(rows), gain_bits=group_total([r[i] for r in rows]))
                             for g, rows in sorted(groups.items())], seed)["summary"]
                 for i, m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def decision(stats):
    if all(s[m]["mean"] > .01 and s[m]["low"] > 0 for s in stats for m in ("first_base", "first_second")):
        return "FIRST_GAIN"
    if all(s["second_base"]["mean"] > .01 and s["second_base"]["low"] > 0
           and s["first_second"]["mean"] < -.01 and s["first_second"]["high"] < 0 for s in stats):
        return "SECOND_GAIN"
    if all(s["first_base"]["low"] >= -.01 and s["first_base"]["high"] <= .01 for s in stats):
        return "SMALL_FIRST_GAP"
    return "UNRESOLVED"


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(prior.corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        data, events = prepare(frame)
        fitted = tables(events, audit)
        data["support"] = support(data, events, fitted)
        prepared[v] = (data, events, fitted)
    if not all(d["support"]["passes"] for d, _, _ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: d for v, (d, _, _) in prepared.items()})
    views = {v: score(d, e, f, audit, 1416000+i) for i, (v, (d, e, f)) in enumerate(prepared.items())}
    return dict(outcome=decision([d["summaries"] for d in views.values()]), views=views)


def selfcheck(audit):
    row = dict(source_index=1, locus="l", page="p", group="g", fold=0,
               line="ay b xy qa ar qt last")
    peer = row | dict(source_index=2, locus="l2", fold=1, line="ay b xy oa ar qt last")
    data, events = prepare([row, peer])
    assert data["records"][0]["targets"] == [[3, True, False, True],
                                            [4, True, False, False], [5, True, False, True]]
    cell = events[0][2]
    assert cell == ("y", 2, False)
    fitted = tables(events, audit)
    assert fitted[0][0][cell] == 1 and fitted[0][1][cell] == 0
    probs = [probabilities(fitted[0], cell, (True, False), q, audit) for q in (True, False)]
    assert all(abs(float(sum(p))-1) < 1e-12 for p in zip(*probs, strict=True))
    assert group_total([-1e-16, 0.]) == 0 and group_total([-1e-6, 0.]) == -1e-6


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed == prior.sources() and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: position, off-fold mass and near-zero group signs verified")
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

            result = evaluate(read, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "remote opening cues")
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
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
