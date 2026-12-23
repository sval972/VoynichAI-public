"""Compare two future glyph cues at identical local stopping margins."""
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
from tools import E1477 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1478"
REG = "data/metadata/E1478_registration.json"
CAP = prior.CAP
sources, counts, fits = prior.sources, prior.counts, prior.fits
METRICS = ("next_base", "second_base", "next_second")


def prepare(frame, audit):
    records = []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        words = line["line"].split(" ")
        stream = "".join(words)
        candidates, excluded = [], []
        totals = Counter()
        offset = 0
        for j, word in enumerate(words):
            for i in range(1, len(word)):
                totals["opportunities"] += 1
                if j == len(words)-1:
                    totals["last_word_excluded"] += 1
                    excluded.append([j, i, "last_word"])
                    continue
                future = (word[i+1:]+"".join(words[j+1:]))[:2] if audit else stream[offset+i+1:offset+i+3]
                if len(future) != 2:
                    totals["short_future_excluded"] += 1
                    excluded.append([j, i, "short_future"])
                    continue
                if "q" in future:
                    totals["q_excluded"] += 1
                    totals["q_first"] += future[0] == "q"
                    totals["q_second"] += future[1] == "q"
                    excluded.append([j, i, "q", future])
                    continue
                role = "first" if j == 0 else "inner"
                cell = role, min(i+1, 8), word[i], word[i-1]
                candidates.append((j, i, cell, tuple(future), i == len(word)-1))
            offset += len(word)
        totals["eligible"] = len(candidates)
        totals["stops"] = sum(y for _, _, _, _, y in candidates)
        for key in ("opportunities", "last_word_excluded", "short_future_excluded", "q_excluded", "q_first", "q_second"):
            totals[key] += 0
        assert totals["opportunities"] == sum(totals[k] for k in (
            "last_word_excluded", "short_future_excluded", "q_excluded", "eligible"))
        row.update(totals)
        row.update(words=len(words), exclusion_digest=sha256(encode(excluded)).hexdigest())
        records.append((row, candidates))
    return records


def probabilities(table, cell, audit):
    n, y = table
    ratio = Fraction if audit else lambda a, b: a/b
    parent = ratio(2*y[()]+1, 2*n[()]+2)
    for key in (cell[:2], cell[:3]):
        parent = (y[key]+16*parent)/(n[key]+16)
    total = n[cell]
    baseline = (y[cell]+16*parent)/(total+16)
    cues = []
    for side in range(2):
        keys = [(cell, side, glyph) for glyph in base.ALPHABET if n[cell, side, glyph]]
        assert sum(n[k] for k in keys) == total and sum(y[k] for k in keys) == y[cell]
        values = {k[2]: (total*ratio(y[k], n[k])+16*parent)/(total+16) for k in keys}
        mean = sum(n[k]*values[k[2]] for k in keys)/total
        assert mean == baseline if audit else abs(mean-baseline) < 1e-12
        cues.append(values)
    return baseline, cues


def readiness(frame, audit):
    records = prepare(frame, audit)
    tables = fits(records, audit)
    kept, groups, disagree_groups = [], set(), set()
    totals = Counter()
    for row, candidates in records:
        n = tables[row["fold"]][0]
        digest, active = [], []
        for j, i, cell, cues, y in candidates:
            sizes = [n[cell, side, cue] for side, cue in enumerate(cues)]
            digest.append([j, i, list(cell), list(cues), y, sizes])
            if min(sizes) >= 6:
                active.append((cell, cues, y))
        row.update(event_digest=sha256(encode(digest)).hexdigest(), supported=len(active),
                   supported_stops=sum(y for _, _, y in active), disagree=sum(a != b for _, (a, b), _ in active))
        totals.update({k: v for k, v in row.items() if k in (
            "words", "opportunities", "last_word_excluded", "short_future_excluded", "q_excluded", "q_first", "q_second",
            "eligible", "stops", "supported", "supported_stops", "disagree")})
        if active:
            kept.append((row, active))
            groups.add(row["group"])
        if row["disagree"]:
            disagree_groups.add(row["group"])
    n, stops = totals["supported"], totals["supported_stops"]
    support = dict(totals) | dict(lines=len(records), groups=len(groups), disagree_groups=len(disagree_groups),
                                  supported_continues=n-stops)
    passes = n >= 1000 and len(groups) >= 20 and min(stops, n-stops) >= 100 and totals["disagree"] >= 100 and len(disagree_groups) >= 12
    return dict(records=[r for r, _ in records], support=support, passes=passes), tables, kept


def score(data, tables, kept, audit, seed):
    groups, cache = defaultdict(list), {}
    for row, active in kept:
        values = []
        for cell, cues, y in active:
            key = row["fold"], cell
            if key not in cache:
                cache[key] = probabilities(tables[row["fold"]], cell, audit)
            baseline, laws = cache[key]
            p, q = [law[cue] for law, cue in zip(laws, cues, strict=True)]
            b, a, z = (baseline, p, q) if y else (1-baseline, 1-p, 1-q)
            values.append([log2(float(a/b)), log2(float(z/b)), log2(float(a/z))])
        gains = list(map(fsum, zip(*values, strict=True)))
        row["gains"] = gains
        groups[row["group"]].append((len(active), gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, metric in enumerate(METRICS):
        sample = []
        for group, rows in sorted(groups.items()):
            n = sum(n for n, _ in rows)
            gain = fsum(v[i] for _, v in rows)
            sample.append(dict(group=group, glyphs=n, gain_bits=0.0 if abs(gain) <= n*1e-12 else gain))
        summaries[metric] = sampler(sample, seed)["summary"]
    return data | dict(summaries=summaries)


def decision(stats):
    def wins(key, sign=1):
        return all(sign*s[key]["mean"] > .005 and sign*s[key]["low" if sign == 1 else "high"] > 0 for s in stats)
    if wins("next_base") and wins("next_second"):
        return "NEXT_ADVANTAGE"
    if wins("second_base") and wins("next_second", -1):
        return "SECOND_ADVANTAGE"
    if wins("next_base", -1) and wins("second_base", -1):
        return "BASE_ADVANTAGE"
    if wins("next_base") and wins("second_base"):
        return "BOTH_USEFUL"
    if all(-.005 <= s[k]["low"] and s[k]["high"] <= .005 for s in stats for k in METRICS):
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
    views = {v: score(*d, audit, 1478000+i) for i, (v, d) in enumerate(ready.items())}
    return dict(views=views, outcome=decision([d["summaries"] for d in views.values()]))


def selfcheck(audit):
    def frame(text):
        return [dict(source_index=0, locus="owned", page="p", group="g", fold=0, line=text)]
    row, events = prepare(frame("ado la ar"), audit)[0]
    assert events[:2] == [(0, 1, ("first", 2, "d", "a"), ("o", "l"), False),
                          (0, 2, ("first", 3, "o", "d"), ("l", "a"), True)]
    assert row["last_word_excluded"] == 1
    assert prepare(frame("ado la ar"), audit) == prepare(frame("ado la ar"), not audit)
    assert prepare(frame("ad qo ar"), audit)[0][0]["q_first"] == 1
    assert prepare(frame("ad oq ar"), audit)[0][0]["q_second"] == 1
    assert prepare(frame("ad o a"), audit)[0][0]["short_future_excluded"] == 0
    assert prepare(frame("ad a"), audit)[0][0]["short_future_excluded"] == 1
    split_lines = prepare(frame("ad o")+frame("aa dd oo"), audit)
    assert split_lines[0][0]["short_future_excluded"] == 1
    cell = "inner", 3, "a", "d"
    fixture = [(dict(fold=0), [(i, 2, cell, cues, y) for i, (cues, y) in enumerate([
        (("a", "o"), True), (("a", "o"), True), (("o", "a"), True),
        (("o", "a"), False), (("o", "o"), False)])])]
    table = counts(fixture)
    p, pair = probabilities(table, cell, audit)
    assert pair[0]["o"] < p < pair[0]["a"]
    assert all(0 < x < 1 for cue in pair for x in cue.values())
    assert fits(fixture, audit) == fits(fixture, not audit)
    support_fixture = frame("aa aa aa")*4
    assert not readiness(support_fixture, audit)[0]["passes"]
    rows = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5, words=63,
                 opportunities=4033, last_word_excluded=63, short_future_excluded=1, q_excluded=100,
                 q_first=70, q_second=30, eligible=3869, exclusion_digest="b"*64, event_digest="a"*64,
                 stops=63, supported=3800, supported_stops=60, disagree=3500,
                 gains=[-.123456789012345]*3) for i in range(1700)]
    envelope = dict(views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(envelope)
    assert len(raw)+32768 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == envelope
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
        print(f"{phase}: future cue, common support, exact margins and {owned_bytes:,}-byte envelope passed")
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
            base.near(result, base.readgz(path), "future stopping cues")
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
