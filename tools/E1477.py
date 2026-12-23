"""Test within-word recurrence cues while preserving stopping margins."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1472 as runtime

base, archive, encode = runtime.base, runtime.archive, runtime.encode
OUT = "results/E1477"
REG = "data/metadata/E1477_registration.json"
CAP = runtime.CAP
sources = runtime.sources
METRICS = ("current_base", "preceding_base", "current_preceding", "current_shift", "preceding_shift")


def events(word, role, audit):
    seen = {word[0]}
    for i in range(2, len(word)):
        previous, recent = word[i-1:i+1]
        earlier = seen if audit else word[:i-1]
        yield i, (role, min(i+1, 8), recent, previous), (recent in earlier, previous in earlier), i == len(word)-1
        seen.add(previous)


def prepare(frame, audit):
    records = []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        words = line["line"].split(" ")
        candidates = []
        for j, word in enumerate(words):
            role = "first" if j == 0 else "last" if j == len(words)-1 else "inner"
            candidates.extend((j, *event) for event in events(word, role, audit))
        row.update(words=len(words), eligible=len(candidates), stops=sum(y for _, _, _, _, y in candidates))
        records.append((row, candidates))
    return records


def counts(records):
    n, y = Counter(), Counter()
    for _, rows in records:
        for _, _, cell, flags, stop in rows:
            keys = ((), cell[:2], cell[:3], cell, (cell, 0, flags[0]), (cell, 1, flags[1]))
            n.update(keys)
            if stop:
                y.update(keys)
    return n, y


def fits(records, audit):
    if not audit:
        return [counts((r, e) for r, e in records if r["fold"] != f) for f in range(5)]
    full = counts(records)
    return [tuple(a-b for a, b in zip(full, counts((r, e) for r, e in records if r["fold"] == f), strict=True))
            for f in range(5)]


def probabilities(table, cell, audit):
    n, y = table
    ratio = Fraction if audit else lambda a, b: a/b
    p = ratio(2*y[()]+1, 2*n[()]+2)
    for key in (cell[:2], cell[:3]):
        p = (y[key]+16*p)/(n[key]+16)
    total = n[cell]
    base_p = (y[cell]+16*p)/(total+16)
    cue = []
    for side in range(2):
        keys = [(cell, side, z) for z in (False, True)]
        assert sum(n[k] for k in keys) == total and sum(y[k] for k in keys) == y[cell]
        values = [(total*ratio(y[k], n[k])+16*p)/(total+16) for k in keys]
        mean = sum(n[k]*s for k, s in zip(keys, values, strict=True))/total
        assert mean == base_p if audit else abs(mean-base_p) < 1e-12
        cue.append(values)
    return base_p, cue


def readiness(frame, audit):
    records = prepare(frame, audit)
    tables = fits(records, audit)
    kept, groups, disagree_groups = [], set(), set()
    counts = Counter()
    for row, candidates in records:
        n = tables[row["fold"]][0]
        digest, active = [], []
        for j, i, cell, flags, y in candidates:
            sizes = [n[cell, side, z] for side in range(2) for z in (False, True)]
            digest.append([j, i, list(cell), list(flags), y, sizes])
            if min(sizes) >= 5:
                active.append((cell, flags, y))
        row["event_digest"] = sha256(encode(digest)).hexdigest()
        row["supported"] = len(active)
        row["supported_stops"] = sum(y for _, _, y in active)
        row["disagree"] = sum(a != b for _, (a, b), _ in active)
        counts.update({k: row[k] for k in ("words", "eligible", "stops", "supported", "supported_stops", "disagree")})
        if active:
            kept.append((row, active))
            groups.add(row["group"])
        if row["disagree"]:
            disagree_groups.add(row["group"])
    n, stops = counts["supported"], counts["supported_stops"]
    support = dict(counts) | dict(lines=len(records), groups=len(groups), disagree_groups=len(disagree_groups),
                                  supported_continues=n-stops)
    passes = n >= 500 and len(groups) >= 20 and min(stops, n-stops) >= 100 and counts["disagree"] >= 100 and len(disagree_groups) >= 12
    return dict(records=[r for r, _ in records], support=support, passes=passes), tables, kept


def score(data, tables, kept, audit, seed):
    groups, cache = defaultdict(list), {}
    for row, active in kept:
        values = []
        fold = row["fold"]
        for cell, flags, y in active:
            key = fold, cell
            if key not in cache:
                cache[key] = probabilities(tables[fold], cell, audit)
            base_p, cues = cache[key]
            p, q = [c[flag] for c, flag in zip(cues, flags, strict=True)]
            b, a, z = (base_p, p, q) if y else (1-base_p, 1-p, 1-q)
            values.append([log2(float(a/b)), log2(float(z/b)), log2(float(a/z)),
                           *[float(t-f) for f, t in cues]])
        gains = list(map(fsum, zip(*values, strict=True)))
        row["gains"] = gains
        groups[row["group"]].append((len(active), gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, k in enumerate(METRICS):
        sample = []
        for group, values in sorted(groups.items()):
            n = sum(n for n, _ in values)
            gain = fsum(v[i] for _, v in values)
            sample.append(dict(group=group, glyphs=n, gain_bits=0.0 if abs(gain) <= n*1e-12 else gain))
        summaries[k] = sampler(sample, seed)["summary"]
    return data | dict(summaries=summaries)


def decision(stats):
    def wins(key, sign=1):
        return all(sign*s[key]["mean"] > .005 and sign*s[key]["low" if sign == 1 else "high"] > 0 for s in stats)
    if wins("current_base") and wins("current_preceding"):
        return "CURRENT_ADVANTAGE"
    if wins("preceding_base") and wins("current_preceding", -1):
        return "PRECEDING_ADVANTAGE"
    if wins("current_base", -1) and wins("preceding_base", -1):
        return "BASE_ADVANTAGE"
    if wins("current_base") and wins("preceding_base"):
        return "BOTH_USEFUL"
    if all(-.005 <= s[k]["low"] and s[k]["high"] <= .005 for s in stats for k in METRICS[:3]):
        return "SMALL_GAPS"
    return "UNRESOLVED"


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    ready = {}
    for view in base.VIEWS:
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        ready[view] = readiness(frame, audit)
    if not all(d[0]["passes"] for d in ready.values()):
        return dict(views={v: d[0] for v, d in ready.items()}, outcome="UNASSESSABLE_SUPPORT")
    views = {v: score(*d, audit, 1477000+i) for i, (v, d) in enumerate(ready.items())}
    return dict(views=views, outcome=decision([d["summaries"] for d in views.values()]))


def selfcheck(audit):
    assert list(events("ab", "inner", audit)) == []
    assert list(events("aba", "inner", audit)) == [(2, ("inner", 3, "a", "b"), (True, False), True)]
    assert list(events("abaa", "inner", audit))[0][:-1] == list(events("aba", "inner", audit))[0][:-1]
    assert list(events("abcab", "inner", audit)) == list(events("abcab", "inner", not audit))
    cell = "inner", 3, "a", "b"
    fixture = [(dict(fold=0), [(i, 2, cell, flags, y) for i, (flags, y) in enumerate([
        ((True, False), True), ((True, False), True), ((False, True), True), ((False, True), False),
        ((False, False), False)])])]
    n, y = counts(fixture)
    p, pair = probabilities((n, y), cell, audit)
    assert pair[0][0] < p < pair[0][1]
    assert all(0 < x < 1 for q in pair for x in q)
    assert fits(fixture, audit) == fits(fixture, not audit)
    rows = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5, words=63,
                 eligible=4033, event_digest="a"*64, stops=63, supported=4000,
                 supported_stops=60, disagree=3500, gains=[-.123456789012345]*5) for i in range(1700)]
    fixture = dict(views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(fixture)
    assert len(raw)+32768 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == fixture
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
        print(f"{phase}: revisit cues and exact margin checks and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "stopping revisit cues")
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
