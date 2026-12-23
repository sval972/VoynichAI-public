"""Compare left and right cues for the literal ch/sh choice."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1465 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1466"
REG = "data/metadata/E1466_registration.json"
CLOSURE = "data/metadata/E1465_exposure_and_closure.json"
CAP = prior.CAP
METRICS = ("left_base", "right_base", "left_right")


def sources():
    closure = base.load(CLOSURE)
    assert closure["producer"]["status"] == "COMPLETE" and closure["auditor"]["status"] == "AUDIT_PASS"
    assert closure["remaining_passes"] == 0
    return {phase: closure[phase]["outputs"] for phase in ("producer", "auditor")}


def prepare(old, expected, split, folds):
    records, events = [], []
    original, original_novel = Counter(), Counter()
    groups, novel_groups, identities, loci = set(), set(), set(), set()
    counts = Counter()
    for saved in old["records"]:
        row = {k: saved[k] for k in ("source_index", "locus", "page", "group", "fold", "word_count")}
        group = row["group"]
        assert split[group]["split"] == "train" and row["page"] in split[group]["pages"] and row["fold"] == folds[group]
        assert row["source_index"] not in identities and row["locus"] not in loci
        identities.add(row["source_index"])
        loci.add(row["locus"])
        records.append(row)
        n = row["word_count"]
        counts["words"] += n
        row["terminal"] = saved["terminal"]
        counts["terminal"] += len(row["terminal"])
        slots = set()
        for j, i, bench in row["terminal"]:
            assert 0 <= j < n and i >= 0 and bench in prior.BENCHES and (j, i) not in slots
            slots.add((j, i))
        row["targets"] = []
        for j, i, bench, (role, left, offset, tail), right, samples, novel, *score in saved["targets"]:
            assert 0 <= j < n and i >= 0 and (j, i) not in slots and bench in prior.BENCHES
            slots.add((j, i))
            assert role == ("first" if j == 0 else "last" if j == n-1 else "inner")
            assert offset == min(i, 3) and 1 <= tail <= 4 and right in base.ALPHABET
            assert left in base.ALPHABET if i else left == "START"
            assert len(samples) == 2 and len(score) == int(min(samples) >= 4)
            counts["candidates"] += 1
            if score:
                original[bench] += 1
                groups.add(group)
                if novel:
                    original_novel[bench] += 1
                    novel_groups.add(group)
            item = [j, i, bench, [role, offset, tail], left, right]
            row["targets"].append(item)
            if i:
                events.append((row, item, (role, offset, tail), (left, right), bench == "sh"))
    rebuilt = dict(lines=len(records), words=counts["words"], terminal=counts["terminal"],
                   candidates=counts["candidates"], groups=len(groups), novel_groups=len(novel_groups),
                   supported=original.total(), novel=original_novel.total(), by_bench=dict(original),
                   novel_by_bench=dict(original_novel))
    assert rebuilt == old["support"] == expected
    return records, events, counts


def count(events):
    sizes, positives = Counter(), Counter()
    for _, _, position, (left, right), y in events:
        keys = (), position, (position, 0, left), (position, 1, right)
        sizes.update(keys)
        if y:
            positives.update(keys)
    return sizes, positives


def fit(events, audit):
    full = count(events) if audit else None
    tables = []
    for f in range(5):
        if audit:
            removed = count(e for e in events if e[0]["fold"] == f)
            tables.append(tuple(a-b for a, b in zip(full, removed, strict=True)))
        else:
            tables.append(count(e for e in events if e[0]["fold"] != f))
    return tables


def probability(table, cell, signs, audit):
    n, q = table
    ratio = Fraction if audit else lambda a, b: a/b
    broad = ratio(2*q[()]+1, 2*n[()]+2)
    base_p = (q[cell]+16*broad)/(n[cell]+16)
    keys = [(cell, side, sign) for side, sign in enumerate(signs)]
    return [base_p, *((q[k]+16*base_p)/(n[k]+16) for k in keys)]


def support(old, expected, split, folds, audit):
    records, events, original = prepare(old, expected, split, folds)
    tables = fit(events, audit)
    kept, groups, classes = [], set(), Counter()
    for row, item, cell, signs, y in events:
        n = tables[row["fold"]][0]
        sizes = [n[cell, side, sign] for side, sign in enumerate(signs)]
        item.append(sizes)
        if min(sizes) >= 6:
            kept.append((row, item, cell, signs, y))
            groups.add(row["group"])
            classes["sh" if y else "ch"] += 1
    support = dict(lines=len(records), candidates=original["candidates"], terminal=original["terminal"],
                   two_sided=len(events), word_opening=original["candidates"]-len(events),
                   supported=len(kept), groups=len(groups), by_bench={b: classes[b] for b in prior.BENCHES})
    passes = len(kept) >= 120 and len(groups) >= 15 and min(classes[b] for b in prior.BENCHES) >= 25
    return dict(records=records, support=support, passes=passes), tables, kept


def score(data, tables, kept, audit, seed):
    groups = defaultdict(list)
    ties = Counter()
    for row, item, cell, signs, y in kept:
        probs = probability(tables[row["fold"]], cell, signs, audit)
        probs = probs if y else [1-p for p in probs]
        b, l, r = probs
        gains = [log2(float(l/b)), log2(float(r/b)), log2(float(l/r))]
        assert abs(gains[0]-gains[1]-gains[2]) < 1e-12
        item.append([list(map(float, probs)), gains])
        groups[row["group"]].append(gains)
        for k, gain in zip(METRICS, gains, strict=True):
            ties[k] += abs(gain) <= 1e-12
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, k in enumerate(METRICS):
        sample = []
        for group, rows in sorted(groups.items()):
            gain = fsum(r[i] for r in rows)
            sample.append(dict(group=group, glyphs=len(rows), gain_bits=0.0 if abs(gain) <= len(rows)*1e-12 else gain))
        summaries[k] = sampler(sample, seed)["summary"]
    return data | dict(summaries=summaries, ties=dict(ties))


def decision(stats):
    def wins(key, sign):
        return all(sign*s[key]["mean"] > .01 and sign*s[key]["low" if sign == 1 else "high"] > 0 for s in stats)
    if wins("left_base", 1) and wins("left_right", 1):
        return "LEFT_ADVANTAGE"
    if wins("right_base", 1) and wins("left_right", -1):
        return "RIGHT_ADVANTAGE"
    if wins("left_base", -1) and wins("right_base", -1):
        return "BASE_ADVANTAGE"
    if wins("left_base", 1) and wins("right_base", 1):
        return "BOTH_USEFUL"
    if all(-.01 <= v["low"] and v["high"] <= .01 for s in stats for v in s.values()):
        return "SMALL_GAPS"
    return "UNRESOLVED"


def evaluate(read, audit):
    phase = "auditor" if audit else "producer"
    saved = read(f"results/E1465/{phase}.json.gz")
    assert saved["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    expected = base.load(CLOSURE)["auditor"]["views"]
    prepared = {v: support(saved["views"][v], expected[v]["support"], split, folds, audit) for v in base.VIEWS}
    if not all(d[0]["passes"] for d in prepared.values()):
        return dict(views={v: d[0] for v, d in prepared.items()}, outcome="UNASSESSABLE_SUPPORT")
    views = {v: score(*d, audit, 1466000+i) for i, (v, d) in enumerate(prepared.items())}
    return dict(views=views, outcome=decision([d["summaries"] for d in views.values()]))


def selfcheck(audit):
    cell = "inner", 1, 2
    events = [(dict(fold=f), None, cell, signs, y) for f, signs, y in
              [(1, ("a", "o"), True), (1, ("a", "e"), True), (2, ("i", "o"), False), (0, ("a", "o"), False)]]
    table = fit(events, audit)[0]
    reflected = [(row, item, c, tuple(reversed(signs)), y) for row, item, c, signs, y in events]
    b, l, r = probability(table, cell, ("a", "o"), audit)
    assert 0 < r < b < l < 1
    assert [b, r, l] == probability(fit(reflected, audit)[0], cell, ("o", "a"), audit)
    peer = probability(table, cell, ("a", "o"), not audit)
    assert all(abs(float(x-y)) < 1e-12 for x, y in zip((b, l, r), peer, strict=True))
    assert probability(table, cell, ("x", "x"), audit) == [b, b, b]
    rows = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5, word_count=63,
                 targets=[[60, 51, "sh", ["inner", 3, 4], "o", "a", [13, 16],
                           [[.123456789012345]*3, [-.123456789012345]*3]]]*5,
                 terminal=[[60, 51, "ch"]]*3) for i in range(1700)]
    full = dict(views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(full)
    assert len(raw)+32768 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == full
    return len(raw)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: reflection and matched binary forecasts and {owned_bytes:,}-byte owned envelope passed")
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

            result = evaluate(read, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            path = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {path: base.sha(path)}
            base.near(result, base.readgz(path), "ch/sh neighbor direction")
        output = f"{OUT}/{phase}.json.gz"
        raw = encode(result)
        assert len(raw) < CAP
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        views = {v: {k: val for k, val in d.items() if k != "records"} for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, archive_bytes=len(raw), sources_consumed=consumed,
                       seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
