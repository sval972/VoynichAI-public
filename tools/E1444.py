"""Compare same- and cross-witness y cues on aligned TRAIN junctions."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1416 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1444"
REG = "data/metadata/E1444_registration.json"
CAP = prior.CAP
METRICS = ("own_base", "cross_base", "own_cross")


def sources():
    return {phase: prior.prior.sources() for phase in ("producer", "auditor")}


def mask(left, right, audit):
    y, q = left.endswith("y"), right.startswith("q")
    if audit:
        return left[:len(left)-int(y)], right[int(q):], y, q
    return left.removesuffix("y"), right.removeprefix("q"), y, q


def prepare(frames, audit):
    indexes = [{r["locus"]: r for r in f} for f in frames]
    records, events = [], []
    for locus in sorted(indexes[0].keys() | indexes[1].keys()):
        lines = [idx.get(locus) for idx in indexes]
        available = [r for r in lines if r is not None]
        exemplar = available[0]
        row = {k: exemplar[k] for k in ("locus", "group", "fold", "page")}
        row["source_indices"] = [None if r is None else r["source_index"] for r in lines]
        records.append(row)
        if len(available) != 2:
            row["status"] = "MISSING"
            continue
        assert all(lines[0][k] == lines[1][k] for k in ("group", "fold", "page"))
        words = [r["line"].split(" ") for r in lines]
        if len(words[0]) != len(words[1]):
            row["status"] = "COUNT_DISAGREEMENT"
            continue
        row["status"] = "SAME_COUNT"
        row["rejected"] = []
        for i in range(1, len(words[0])):
            a, b = [mask(w[i-1], w[i], audit) for w in words]
            if not all(a[:2]) or a[:2] != b[:2]:
                row["rejected"].append(i)
                continue
            role = "last" if i == len(words[0])-1 else "second" if i == 1 else "inner"
            cell = min(len(a[0]), 5), min(len(a[1]), 5), role
            cues, outcomes = (a[2], b[2]), (a[3], b[3])
            item = [i, *cell, *cues, *outcomes]
            row.setdefault("targets", []).append(item)
            events.append((row, item, cell, cues, outcomes))
    return records, events


def support(events, target, discordant):
    subset = [e for e in events if not discordant or e[3][0] != e[3][1]]
    n, groups = len(subset), len({e[0]["group"] for e in subset})
    positive = sum(e[4][target] for e in subset)
    limits = (50, 12, 10) if discordant else (400, 20, 30)
    passes = n >= limits[0] and groups >= limits[1] and min(positive, n-positive) >= limits[2]
    return dict(junctions=n, groups=groups, positives=positive, negatives=n-positive, passes=passes)


def analyze(events, target, audit, seed):
    tables = prior.tables([(r, item[0], cell, (y[target], y[1-target]), q[target])
                           for r, item, cell, y, q in events], audit)
    grouped = {"full": defaultdict(list), "discordant": defaultdict(list)}
    for row, item, cell, cues, q in events:
        own, cross = cues[target], cues[1-target]
        b, o, x = prior.probabilities(tables[row["fold"]], cell, (own, cross), q[target], audit)
        gains = [prior.prior.log_ratio(a, z, audit) for a, z in ((o, b), (x, b), (o, x))]
        assert abs(gains[0]-gains[1]-gains[2]) < 1e-12
        item.append(gains)
        grouped["full"][row["group"]].append(gains)
        if own != cross:
            grouped["discordant"][row["group"]].append(gains)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    results = {}
    for offset, (scope, groups) in enumerate(grouped.items()):
        scope_support = support(events, target, offset == 1)
        data = dict(support=scope_support)
        results[scope] = data
        if scope_support["passes"]:
            data["summaries"] = {m: sampler([
                dict(group=g, glyphs=len(rows), gain_bits=prior.group_total([r[i] for r in rows]))
                for g, rows in sorted(groups.items())], seed+offset)["summary"] for i, m in enumerate(METRICS)}
    return results


def evaluate(read, phase, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    frames = []
    for view in base.VIEWS:
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        frames.append(frame)
    records, events = prepare(frames, audit)
    views = {view: analyze(events, i, audit, 1444000+2*i) for i, view in enumerate(base.VIEWS)}
    full = [d["full"] for d in views.values()]
    discordant = [d["discordant"] for d in views.values()]
    outcome = {}
    if not all(d["support"]["passes"] for d in full):
        outcome["full"] = "UNASSESSABLE_SUPPORT"
    elif all(d["summaries"]["cross_base"]["mean"] > .01 and d["summaries"]["cross_base"]["low"] > 0 for d in full):
        outcome["full"] = "CROSS_GAIN"
    else:
        outcome["full"] = "UNRESOLVED"
    if not all(d["support"]["passes"] for d in discordant):
        outcome["discordant"] = "UNASSESSABLE_SUPPORT"
    elif all(d["summaries"]["own_cross"]["mean"] > .01 and d["summaries"]["own_cross"]["low"] > 0 for d in discordant):
        outcome["discordant"] = "OWN_ADVANTAGE"
    elif all(d["summaries"]["own_cross"]["mean"] < -.01 and d["summaries"]["own_cross"]["high"] < 0 for d in discordant):
        outcome["discordant"] = "CROSS_ADVANTAGE"
    else:
        outcome["discordant"] = "UNRESOLVED"
    alignment = dict(loci=dict(Counter(r["status"] for r in records)),
                     matched_loci=sum("targets" in r for r in records),
                     rejected_junctions=sum(len(r.get("rejected", [])) for r in records),
                     q_disagreements=sum(q[0] != q[1] for _, _, _, _, q in events))
    return dict(views=views, outcome=outcome, records=records, alignment=alignment)


def selfcheck(audit):
    prior.selfcheck(audit)
    row = dict(locus="a", group="g", fold=0, page="p", source_index=1, line="ay qor ky")
    other = row | dict(source_index=3, line="a or ky")
    records, events = prepare([[row], [other, other | dict(locus="b")]], audit)
    assert records[1]["status"] == "MISSING" and records[0]["rejected"] == [2]
    _, item, cell, cues, q = events[0]
    assert item[0] == 1 and cell == (1, 2, "second") and cues == q == (True, False)
    assert mask("y", "q", audit) == ("", "", True, True)
    assert mask("ayy", "qqo", audit) == ("ay", "qo", True, True)


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: aligned loci, exact masking, held-fold and normalization checks passed")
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
            base.near(result, base.readgz(p), "cross-witness q/y transport")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        views = {v: {k: val for k, val in d.items() if k not in ("records", "donor_sizes")}
                 for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views, alignment=result["alignment"],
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
