"""Compare a pooled ch/sh continuation with separate context states."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json
from math import fsum, log2
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1464 as runtime

base, archive, encode = runtime.base, runtime.archive, runtime.encode
OUT = "results/E1465"
REG = "data/metadata/E1465_registration.json"
CAP = runtime.CAP
BENCHES = ("ch", "sh")


def offsets(word, audit):
    if audit:
        return [i-1 for i in range(1, len(word)) if word[i] == "h" and word[i-1] in "cs"]
    return [m.start() for m in re.finditer(r"[cs]h", word)]


def prepare(frame, audit):
    records, events = [], []
    membership = defaultdict(int)
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        words = line["line"].split(" ")
        row.update(word_count=len(words), terminal=[], targets=[])
        records.append(row)
        for j, word in enumerate(words):
            membership[word] |= 1 << row["fold"]
            role = "first" if j == 0 else "last" if j == len(words)-1 else "inner"
            for i in offsets(word, audit):
                bench = word[i:i+2]
                if i+2 == len(word):
                    row["terminal"].append([j, i, bench])
                    continue
                key = role, word[i-1] if i else "START", min(i, 3), min(len(word)-i-2, 4)
                target = word[i+2]
                item = [j, i, bench, list(key), target]
                row["targets"].append(item)
                events.append((row, item, key, bench, target, word))
    return records, events, membership


def count(events):
    rows = defaultdict(Counter)
    for _, _, cell, bench, target, _ in events:
        rows[()][target] += 1
        rows[cell, bench][target] += 1
    return rows


def fits(events, audit):
    if not audit:
        return [count(e for e in events if e[0]["fold"] != f) for f in range(5)]
    all_rows = count(events)
    result = []
    for f in range(5):
        held = count(e for e in events if e[0]["fold"] == f)
        result.append({k: d-held.get(k, Counter()) for k, d in all_rows.items()})
    return result


def balance(table, cell, target, audit):
    ratio = Fraction if audit else lambda a, b: a/b
    broad = table.get((), Counter())
    q = ratio(2*broad[target]+1, 2*broad.total()+len(base.ALPHABET))
    rows = [table.get((cell, bench), Counter()) for bench in BENCHES]
    totals = [r.total() for r in rows]
    m = min(totals)
    assert m > 0
    distinct = [(ratio(m*r[target], n)+8*q)/(m+8) for r, n in zip(rows, totals, strict=True)]
    if audit:
        shared = (sum(Fraction(m*r[target], n) for r, n in zip(rows, totals, strict=True))+16*q)/(2*m+16)
        assert shared == sum(distinct)/2
    else:
        shared = sum(distinct)/2
    return shared, dict(zip(BENCHES, distinct, strict=True))


def prepare_view(frame, audit):
    records, events, membership = prepare(frame, audit)
    tables = fits(events, audit)
    supported, all_counts, novel_counts = [], Counter(), Counter()
    groups, novel_groups = set(), set()
    for row, item, cell, bench, target, word in events:
        table = tables[row["fold"]]
        n = [table.get((cell, name), Counter()).total() for name in BENCHES]
        novel = membership[word] & ~(1 << row["fold"]) == 0
        item.extend([n, novel])
        if min(n) >= 4:
            supported.append((row, item, cell, bench, target, novel))
            all_counts[bench] += 1
            groups.add(row["group"])
            if novel:
                novel_counts[bench] += 1
                novel_groups.add(row["group"])
    support = dict(lines=len(records), words=sum(r["word_count"] for r in records), candidates=len(events),
                   terminal=sum(len(r["terminal"]) for r in records), supported=len(supported), groups=len(groups),
                   by_bench={b: all_counts[b] for b in BENCHES}, novel=novel_counts.total(),
                   novel_groups=len(novel_groups), novel_by_bench={b: novel_counts[b] for b in BENCHES})
    passes = len(supported) >= 150 and len(groups) >= 15 and min(all_counts[b] for b in BENCHES) >= 25
    novel_passes = novel_counts.total() >= 40 and len(novel_groups) >= 10 and min(novel_counts[b] for b in BENCHES) >= 10
    return dict(records=records, support=support, passes=passes, novel_passes=novel_passes), tables, supported


def score(data, tables, supported, audit, seed, include_novel):
    groups, novel_groups = defaultdict(list), defaultdict(list)
    for row, item, cell, bench, target, novel in supported:
        shared, distinct = balance(tables[row["fold"]], cell, target, audit)
        own = distinct[bench]
        gain = log2(float(own/shared))
        item.append([float(shared), float(own), gain])
        groups[row["group"]].append(gain)
        if novel and include_novel:
            novel_groups[row["group"]].append(gain)
    sampler = base.reference_bootstrap if audit else base.bootstrap

    def summarize(groups):
        rows = []
        for group, scores in sorted(groups.items()):
            gain = fsum(scores)
            rows.append(dict(group=group, glyphs=len(scores), gain_bits=0.0 if abs(gain) <= len(scores)*1e-12 else gain))
        return sampler(rows, seed)["summary"]

    data["summary"] = summarize(groups)
    if include_novel:
        data["novel_summary"] = summarize(novel_groups)
    return data


def decision(stats):
    if all(s["mean"] > .01 and s["low"] > 0 for s in stats):
        return "DISTINCT_GAIN"
    if all(s["mean"] < -.01 and s["high"] < 0 for s in stats):
        return "SHARED_GAIN"
    if all(-.01 <= s["low"] and s["high"] <= .01 for s in stats):
        return "SMALL_GAP"
    return "UNRESOLVED"


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for view in base.VIEWS:
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[view] = prepare_view(frame, audit)
    if not all(d[0]["passes"] for d in prepared.values()):
        return dict(views={v: d[0] for v, d in prepared.items()}, outcome="UNASSESSABLE_SUPPORT")
    novel = all(d[0]["novel_passes"] for d in prepared.values())
    views = {v: score(*d, audit, 1465000+i, novel) for i, (v, d) in enumerate(prepared.items())}
    return dict(views=views, outcome=decision([d["summary"] for d in views.values()]))


def selfcheck(audit):
    assert offsets("chshoch", audit) == [0, 2, 5]
    assert offsets("cth", audit) == []
    fixture = dict(source_index=1, locus="l", page="p", group="g", fold=0, line="cho c sh shody")
    records, events, _ = prepare([fixture], audit)
    assert records[0]["terminal"] == [[2, 0, "sh"]]
    assert [(e[2], e[3], e[4]) for e in events] == [(('first','START',0,1),'ch','o'), (('last','START',0,3),'sh','o')]
    cell = "inner", "START", 0, 2
    table = {(): Counter({"o": 108, "a": 24}), (cell, "ch"): Counter({"o": 100, "a": 20}),
             (cell, "sh"): Counter({"o": 8, "a": 4})}
    scores = [balance(table, cell, a, audit) for a in base.ALPHABET]
    assert abs(fsum(p for p, _ in scores)-1) < 1e-12
    assert all(abs(fsum(d[b] for _, d in scores)-1) < 1e-12 for b in BENCHES)
    p, d = balance(table, cell, "o", audit)
    assert d["ch"] > p > d["sh"] and abs(float(p-(d["ch"]+d["sh"])/2)) < 1e-12
    rows = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5, word_count=63,
                 targets=[[60, 51, "sh", ["inner", "o", 3, 4], "a", [13, 16], False,
                           [.123456789012345, .123456789012345, -.123456789012345]]]*7,
                 terminal=[[60, 51, "ch"]]*3) for i in range(1700)]
    full = dict(views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(full)
    assert len(raw)+32768 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == full
    return len(raw)


def sources():
    return base.load("data/metadata/E1463_registration.json")["sources"]


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: literal projection and balanced continuation and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "shared versus distinct continuation")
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
