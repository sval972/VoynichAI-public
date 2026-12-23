"""Score fixed ending assignment with matched local stem context."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from heapq import heapify, heappop
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1459 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1463"
REG = "data/metadata/E1463_registration.json"
CAP = prior.CAP
METRICS = ("onset_local", "third_local", "onset_third")


def rank(group, index, position):
    raw = json.dumps([group, index, position], ensure_ascii=True, separators=(",", ":")).encode("utf8")
    return sha256(raw).hexdigest(), index, position


def prepare(frame, audit):
    lines, words = [], defaultdict(list)
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        all_words = line["line"].split(" ")
        row.update(words=len(all_words), eligible=0)
        lines.append(row)
        for i, w in enumerate(all_words):
            if len(w) < 6:
                continue
            role = "first" if i == 0 else "last" if i == len(all_words)-1 else "inner"
            prefix, end = w[:-2], w[-2:]
            key = row["group"], role, len(w), prefix[-2:]
            item = rank(row["group"], row["source_index"], i), row["fold"], prefix, end
            words[key].append(item)
            row["eligible"] += 1
    paired, leftovers = [], []
    for key, rows in sorted(words.items()):
        if audit:
            ordered = list(rows)
            heapify(ordered)
            ordered = [heappop(ordered) for _ in rows]
        else:
            ordered = sorted(rows)
        paired.extend((key, ordered[i], ordered[i+1]) for i in range(0, len(ordered)-1, 2))
        if len(ordered) % 2:
            leftovers.append(list(ordered[-1][0][1:]))
    assert 2*len(paired)+len(leftovers) == sum(r["eligible"] for r in lines)
    return lines, words, paired, leftovers


def informative(a, b):
    _, _, x, s = a
    _, _, y, t = b
    return x != y and s != t and (x[0] != y[0] or x[-3] != y[-3])


def count(events):
    table = defaultdict(Counter)
    for (_, role, length, context), (_, _, prefix, ending) in events:
        cell = role, length, context
        for key in ((), cell[:2], cell, ("onset", *cell, prefix[0]), ("third", *cell, prefix[-3])):
            table[key][ending] += 1
    return table


def fitted(words, audit):
    events = [(key, item) for key, rows in words.items() for item in rows]
    full = count(events) if audit else None
    fits = []
    for fold in range(5):
        if audit:
            held = count(e for e in events if e[1][1] == fold)
            rows = {key: c-held.get(key, Counter()) for key, c in full.items()}
        else:
            rows = count(e for e in events if e[1][1] != fold)
        fits.append({key: (c, c.total()) for key, c in rows.items() if c})
    return fits


def mass(table, cell, prefix, ending, mode, audit):
    ratio = Fraction if audit else lambda a, b: a/b
    empty = Counter(), 0
    pooled, n = table.get((), empty)
    p = ratio(2*pooled[ending]+1, 2*n+len(base.ALPHABET)**2)
    cue = prefix[0] if mode == "onset" else prefix[-3]
    for key in (cell[:2], cell, (mode, *cell, cue)):
        row, n = table.get(key, empty)
        p = (row[ending]+16*p)/(n+16)
    return p


def assignment(table, cell, x, y, s, t, mode, audit):
    a = mass(table, cell, x, s, mode, audit)*mass(table, cell, y, t, mode, audit)
    b = mass(table, cell, x, t, mode, audit)*mass(table, cell, y, s, mode, audit)
    return a/(a+b)


def population(lines, pairs, leftovers):
    admitted = [(key[0], a, b) for key, a, b in pairs if informative(a, b)]
    groups = len({g for g, _, _ in admitted})
    return dict(lines=len(lines), original_words=sum(r["words"] for r in lines),
                eligible=sum(r["eligible"] for r in lines), pairs=len(pairs), leftovers=len(leftovers),
                informative=len(admitted), informative_groups=groups,
                onset_varies=sum(a[2][0] != b[2][0] for _, a, b in admitted),
                third_varies=sum(a[2][-3] != b[2][-3] for _, a, b in admitted))


def records(pairs):
    return [[list(key), list(a[0][1:]), list(b[0][1:]), a[1], a[2], a[3], b[2], b[3], informative(a, b)]
            for key, a, b in pairs]


def score(data, words, pairs, audit, seed):
    table = fitted(words, audit)
    membership = defaultdict(int)
    for rows in words.values():
        for _, fold, prefix, ending in rows:
            membership[prefix+ending] |= 1 << fold
    groups = defaultdict(list)
    novel = 0
    for saved, (key, a, b) in zip(data["records"], pairs, strict=True):
        if not saved[-1]:
            continue
        group, *cell = key
        assert a[1] == b[1]
        fold, x, s = a[1:]
        _, y, t = b[1:]
        unfamiliar = all(membership[p+e] & ~(1 << fold) == 0 for p in (x, y) for e in (s, t))
        novel += unfamiliar
        p, q = [float(assignment(table[fold], tuple(cell), x, y, s, t, mode, audit)) for mode in ("onset", "third")]
        a_gain, b_gain = log2(2*p), log2(2*q)
        values = [a_gain, b_gain, a_gain-b_gain]
        saved.append([unfamiliar, p, q, *values])
        groups[group].append(values)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, name in enumerate(METRICS):
        sample = []
        for group, values in sorted(groups.items()):
            gain = fsum(v[i] for v in values)
            sample.append(dict(group=group, glyphs=len(values), gain_bits=0.0 if abs(gain) <= len(values)*1e-12 else gain))
        summaries[name] = sampler(sample, seed)["summary"]
    return data | dict(summaries=summaries, all_four_unfamiliar=novel)


def decision(stats):
    def wins(key, sign):
        return all(sign*s[key]["mean"] > .01 and sign*s[key]["low" if sign == 1 else "high"] > 0 for s in stats)
    if wins("onset_local", 1) and wins("onset_third", 1):
        return "ONSET_ADVANTAGE"
    if wins("third_local", 1) and wins("onset_third", -1):
        return "THIRD_ADVANTAGE"
    if wins("onset_local", -1) and wins("third_local", -1):
        return "LOCAL_ADVANTAGE"
    if all(-.01 <= v["low"] and v["high"] <= .01 for s in stats for v in s.values()):
        return "SMALL_GAPS"
    return "UNRESOLVED"


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views, inputs = {}, {}
    for view in base.VIEWS:
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        lines, words, pairs, leftovers = prepare(frame, audit)
        s = population(lines, pairs, leftovers)
        views[view] = dict(lines=lines, records=records(pairs), leftovers=leftovers, support=s,
                           passes=s["informative"] >= 80 and s["informative_groups"] >= 12)
        inputs[view] = words, pairs
    if not all(v["passes"] for v in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    views = {v: score(d, *inputs[v], audit, 1463000+i) for i, (v, d) in enumerate(views.items())}
    return dict(views=views, outcome=decision([v["summaries"] for v in views.values()]))


def selfcheck(audit):
    def line(i, text, fold=0, group="f1"):
        return dict(source_index=i, locus=str(i), page="p", group=group, fold=fold, line=text)
    fixture = [line(1, "aabcyy o y"), line(2, "obbcdy o y"), line(3, "olbcay o y"),
               line(4, "q q olbcyy"), line(5, "olbcyy o q", 1, "f2"), line(6, "ollbcdy o q")]
    prepared = prepare(fixture, audit)
    assert prepared == prepare(fixture, not audit)
    lines, words, pairs, leftovers = prepared
    assert len(pairs) == 1 and informative(*pairs[0][1:]) and len(leftovers) == 4
    assert population(lines, pairs, leftovers)["eligible"] == 6
    assert fitted(words, audit) == fitted(words, not audit)
    cell = ("first", 6, "bc")
    table = fitted(words, audit)[1]
    for mode in ("onset", "third"):
        p = assignment(table, cell, "aabc", "obbc", "yy", "dy", mode, audit)
        q = assignment(table, cell, "aabc", "obbc", "dy", "yy", mode, audit)
        assert abs(p+q-1) < 1e-12
        assert assignment(table, cell, "aabc", "aabc", "yy", "dy", mode, audit) == .5
        total = fsum(float(mass(table, cell, "aabc", u+v, mode, audit))
                     for u in base.ALPHABET for v in base.ALPHABET)
        assert abs(total-1) < 1e-12
    rows = [[['f999', 'inner', 64, 'bc'], [10000+i, 61], [20000+i, 60], 1,
             "a"*62, "yy", "b"*62, "dy", True, [False, .123456789012345, .123456789012345, -.123456789012345]*2]
            for i in range(5000)]
    full = dict(views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(full)
    assert len(raw)+262144 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == full
    return len(raw)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == prior.prior.previous.sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: disjoint rank matching and ending normalization and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "matched fixed-ending assignment")
        output = f"{OUT}/{phase}.json.gz"
        raw = encode(result)
        assert len(raw) < CAP
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        views = {v: {k: val for k, val in d.items() if k not in ("records", "lines", "leftovers")} for v, d in result["views"].items()}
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
