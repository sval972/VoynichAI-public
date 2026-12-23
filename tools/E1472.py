"""Forecast stopping from age and up to two already emitted signs."""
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
from tools import E1465 as runtime

base, archive, encode = runtime.base, runtime.archive, runtime.encode
OUT = "results/E1472"
REG = "data/metadata/E1472_registration.json"
CAP = runtime.CAP
sources = runtime.sources
METRICS = ("one_age", "two_age", "two_one")


def events(word, role, audit):
    if audit:
        return [(i, (role, min(i+1, 8), c, b), i == len(word)-1)
                for i, (b, c) in enumerate(zip(word, word[1:]), 1)]
    return [(i, (role, min(i+1, 8), word[i], word[i-1]), i+1 == len(word)) for i in range(1, len(word))]


def prepare(frame, audit):
    records = []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        words = line["line"].split(" ")
        candidates = []
        for j, word in enumerate(words):
            role = "first" if j == 0 else "last" if j == len(words)-1 else "inner"
            candidates.extend((j, *event) for event in events(word, role, audit))
        row.update(words=len(words), glyphs=sum(map(len, words)), eligible=len(candidates))
        assert row["glyphs"]-len(words) == len(candidates)
        records.append((row, candidates))
    return records


def counts(rows):
    visits, stops = Counter(), Counter()
    for _, records in rows:
        for _, _, cell, stop in records:
            keys = (), cell[:2], cell[:3], cell
            visits.update(keys)
            if stop:
                stops.update(keys)
    return visits, stops


def fits(records, audit):
    full = counts(records) if audit else None
    result = []
    for f in range(5):
        if audit:
            held = counts((r, e) for r, e in records if r["fold"] == f)
            result.append(tuple(a-b for a, b in zip(full, held, strict=True)))
        else:
            result.append(counts((r, e) for r, e in records if r["fold"] != f))
    return result


def probabilities(table, cell, audit):
    n, y = table
    p = Fraction(2*y[()]+1, 2*n[()]+2) if audit else (2*y[()]+1)/(2*n[()]+2)
    result = []
    for k in (cell[:2], cell[:3], cell):
        p = (y[k]+16*p)/(n[k]+16)
        result.append(p)
    return result


def readiness(frame, audit):
    records = prepare(frame, audit)
    tables = fits(records, audit)
    groups = set()
    roles = defaultdict(Counter)
    tally = Counter()
    kept = []
    for row, candidates in records:
        n = tables[row["fold"]][0]
        encoded = [[j, i, list(cell), y, n[cell]] for j, i, cell, y in candidates]
        row["event_digest"] = sha256(encode(encoded)).hexdigest()
        row["stop_count"] = sum(y for _, _, _, y in candidates)
        active = [(cell, y) for _, _, cell, y in candidates if n[cell] >= 8]
        row["supported"] = len(active)
        row["supported_stops"] = sum(y for _, y in active)
        tally.update({k: row[k] for k in ("words", "glyphs", "eligible", "stop_count", "supported", "supported_stops")})
        for _, _, cell, y in candidates:
            r = roles[cell[0]]
            r["eligible"] += 1
            r["supported"] += n[cell] >= 8
            r["supported_stops"] += y and n[cell] >= 8
        if active:
            groups.add(row["group"])
            kept.append((row, active))
    n, stops = tally["supported"], tally["supported_stops"]
    support = dict(tally) | dict(lines=len(records), groups=len(groups), supported_continues=n-stops, roles=dict(roles))
    passes = n >= 1000 and len(groups) >= 20 and min(stops, n-stops) >= 100
    return dict(records=[r for r, _ in records], support=support, passes=passes), tables, kept


def score(data, tables, kept, audit, seed):
    groups = defaultdict(list)
    cache = {}
    for row, active in kept:
        fold = row["fold"]
        scores = []
        for cell, y in active:
            key = fold, cell, y
            if key not in cache:
                probs = probabilities(tables[fold], cell, audit)
                b, o, t = probs if y else [1-p for p in probs]
                cache[key] = [log2(float(o/b)), log2(float(t/b)), log2(float(t/o))]
            scores.append(cache[key])
        values = list(map(fsum, zip(*scores, strict=True)))
        row["gains"] = values
        groups[row["group"]].append((len(scores), values))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, name in enumerate(METRICS):
        sample = []
        for group, rows in sorted(groups.items()):
            n = sum(n for n, _ in rows)
            gain = fsum(scores[i] for _, scores in rows)
            sample.append(dict(group=group, glyphs=n, gain_bits=0.0 if abs(gain) <= n*1e-12 else gain))
        summaries[name] = sampler(sample, seed)["summary"]
    return data | dict(summaries=summaries)


def decision(stats):
    def wins(key, sign):
        return all(sign*s[key]["mean"] > .01 and sign*s[key]["low" if sign == 1 else "high"] > 0 for s in stats)
    if wins("two_age", 1) and wins("two_one", 1):
        return "TWO_ADVANTAGE"
    if wins("one_age", 1) and wins("two_one", -1):
        return "ONE_ADVANTAGE"
    if wins("one_age", -1) and wins("two_age", -1):
        return "AGE_ADVANTAGE"
    if wins("one_age", 1) and all(-.01 <= s["two_one"]["low"] and s["two_one"]["high"] <= .01 for s in stats):
        return "ONE_SUFFICIENT"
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
    views = {v: score(*d, audit, 1472000+i) for i, (v, d) in enumerate(ready.items())}
    return dict(views=views, outcome=decision([d["summaries"] for d in views.values()]))


def selfcheck(audit):
    assert events("a", "inner", audit) == []
    assert events("abc", "inner", audit) == [(1, ("inner", 2, "b", "a"), False), (2, ("inner", 3, "c", "b"), True)]
    assert events("abc", "inner", audit)[0] == events("abcc", "inner", audit)[0]
    assert events("abcdefghi", "first", audit)[-1] == (8, ("first", 8, "i", "h"), True)
    rows = [dict(source_index=i, locus=str(i), page="p", group=str(i), fold=i, line="ab abc cab") for i in range(5)]
    candidates = prepare(rows, audit)
    assert candidates == prepare(rows, not audit)
    assert fits(candidates, audit) == fits(candidates, not audit)
    table = fits(candidates, audit)[0]
    assert table[0][()] == 20 and table[1][()] == 12
    probs = probabilities(table, ("inner", 2, "b", "a"), audit)
    assert all(0 < p < 1 and p+(1-p) == 1 for p in probs)
    assert probs[2] < probs[1] < probs[0]
    records = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5, words=63,
                    glyphs=4096, eligible=4033, event_digest="a"*64, stop_count=63, supported=4000,
                    supported_stops=60, gains=[-.123456789012345]*3) for i in range(1700)]
    fixture = dict(views={v: dict(records=records) for v in base.VIEWS})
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
        print(f"{phase}: past-only stop events and normalization and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "direct stop context")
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
