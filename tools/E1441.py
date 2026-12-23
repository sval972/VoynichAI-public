"""Evaluate ordinal spelling resemblance in verified neighboring lines."""
from collections import defaultdict
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1440 as seam

prior, base, archive = seam.prior, seam.base, seam.archive
OUT = "results/E1441"
REG = "data/metadata/E1441_registration.json"
CAP = seam.CAP
sources = seam.sources


def aligned(earlier, later, audit):
    length = len(earlier)
    available = range(1, length-1)
    if not audit:
        cells = defaultdict(list)
        for j in available:
            cells[len(earlier[j]), 2*j < length].append(j)
    for i in range(1, min(length, len(later))-1):
        donor, target = earlier[i], later[i]
        early = 2*i < length
        if audit:
            slots = [j for j in available if len(earlier[j]) == len(donor) and (2*j < length) == early]
        else:
            slots = cells[len(donor), early]
        fields, gain = seam.compare(donor, target, [earlier[j] for j in slots], audit)
        yield i, len(donor), len(target), early, slots, fields, gain


def analyze(frame, geom, audit, seed):
    _, links = seam.prepare(frame, geom)
    words = {r["source_index"]: r["line"].split(" ") for r in frame}
    groups, records = defaultdict(list), []
    positions, informative_links = 0, 0
    for group, a, b, *_ in links:
        rows = []
        records.append(dict(group=group, earlier=a, later=b, positions=rows))
        informative = False
        for i, source_len, target_len, early, slots, fields, gain in aligned(words[a], words[b], audit):
            rows.append([i, source_len, target_len, early, slots, *fields, gain])
            positions += 1
            observed, total, n, scale, low, high = fields
            if low != high:
                informative = True
                groups[group].append((gain, observed/scale, total/(n*scale)))
        informative_links += informative
    support = dict(links=len(links), lines=len(frame), positions=positions,
                   informative=sum(map(len, groups.values())), informative_links=informative_links,
                   informative_groups=len(groups))
    passes = support["informative"] >= 100 and informative_links >= 40 and len(groups) >= 15
    data = dict(records=records, support=support, passes=passes)
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = sampler([dict(group=g, glyphs=len(rows), gain_bits=prior.group_total([r[0] for r in rows]))
                       for g, rows in sorted(groups.items())], seed)["summary"]
    summary["observed"], summary["expected"] = [
        sum(sum(r[i] for r in rows)/len(rows) for rows in groups.values())/len(groups) for i in (1, 2)]
    return data | dict(summary=summary)


def selfcheck(audit):
    seam.selfcheck(audit)
    earlier = ["ax", "ab", "ba", "aba", "ad", "bba", "bc", "bb"]
    later = ["cd", "ab", "ba", "aba", "bb", "ac"]
    rows = list(aligned(earlier, later, audit))
    assert [r[0] for r in rows] == [1, 2, 3, 4]
    assert rows[0][4] == rows[1][4] == [1, 2]
    assert rows[2][4] == [3] and rows[3][4] == [4, 6]
    assert rows[0][-1] == .5 and rows[2][-1] == 0


def evaluate(read, phase, audit):
    geometry = read(f"results/E1361/{phase}.json.gz")
    assert geometry["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, geometry["views"][view], audit, 1441000+i)
    if not all(d["passes"] for d in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    stats = [d["summary"] for d in views.values()]
    if all(s["mean"] > .025 and s["low"] > 0 for s in stats):
        outcome = "ALIGNMENT"
    elif all(s["mean"] < -.025 and s["high"] < 0 for s in stats):
        outcome = "DIVERGENCE"
    elif all(s["low"] >= -.025 and s["high"] <= .025 for s in stats):
        outcome = "SMALL_RESIDUAL"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: ordinal positions, half cells and distance checks passed")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path, digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))
            result = evaluate(read, phase, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "adjacent line ordinal resemblance")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        views = {v: {k: val for k, val in d.items() if k not in ("records", "donor_sizes")}
                 for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",
                   dict(error_type=type(error).__name__, error=str(error),
                        sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
