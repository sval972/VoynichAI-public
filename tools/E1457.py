"""Measure exact conditional adjacency of literal one-sign length variants."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from itertools import permutations, product
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1456 as previous

base, archive, encode = previous.base, previous.archive, previous.encode
OUT = "results/E1457"
REG = "data/metadata/E1457_registration.json"
CAP = 4194304


def hit(left, right, audit):
    short, long = sorted((left, right), key=len)
    return previous.inserted(short, long, audit) is not None


def expected(left, right, audit):
    total = len(left)*len(right)
    if audit:
        return sum(hit(a, b, True) for a, b in product(left, right)), total
    short, long = (left, right) if len(left[0]) < len(right[0]) else (right, left)
    small, large = Counter(short), Counter(long)
    count = 0
    for word, multiplicity in large.items():
        deletions = {word[:i]+word[i+1:] for i in range(len(word))}
        count += multiplicity*sum(small[w] for w in deletions)
    return count, total


def pairs(words, audit):
    pools = defaultdict(list)
    keys = []
    for i, word in enumerate(words):
        key = (len(word), i if i in (0, len(words)-1) else None)
        keys.append(key)
        pools[key].append(word)
    cache = {}
    for i, (left, right) in enumerate(zip(keys, keys[1:])):
        if abs(left[0]-right[0]) != 1:
            continue
        key = frozenset((left, right))
        if key not in cache:
            cache[key] = expected(pools[left], pools[right], audit)
        n, d = cache[key]
        observed = hit(words[i], words[i+1], audit)
        assert 0 <= n <= d and (not observed or n > 0) and (observed or n < d)
        yield [i, observed, n, d]


def prepare(frame, audit):
    records = []
    counts = Counter()
    variable_groups = set()
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        words = line["line"].split(" ")
        row.update(boundaries=len(words)-1, pairs=list(pairs(words, audit)))
        records.append(row)
        counts["boundaries"] += row["boundaries"]
        counts["opportunities"] += len(row["pairs"])
        for _, observed, n, d in row["pairs"]:
            counts["hits"] += observed
            counts["forced_hits"] += n == d
            counts["forced_misses"] += n == 0
            if 0 < n < d:
                counts["variable"] += 1
                variable_groups.add(row["group"])
    assert counts["opportunities"] == sum(counts[k] for k in ("forced_hits", "forced_misses", "variable"))
    support = {k: counts[k] for k in ("boundaries", "opportunities", "hits", "forced_hits", "forced_misses", "variable")}
    support.update(lines=len(records), variable_groups=len(variable_groups))
    return dict(records=records, support=support, passes=counts["variable"] >= 100 and len(variable_groups) >= 15)


def score(data, audit, seed):
    groups = defaultdict(list)
    for row in data["records"]:
        if row["pairs"]:
            groups[row["group"]].extend((obs, Fraction(n, d)) for _, obs, n, d in row["pairs"])
    grouped, total = [], Fraction()
    for group, items in sorted(groups.items()):
        expectation = sum(p for _, p in items)
        total += expectation
        difference = sum(obs for obs, _ in items)-expectation
        grouped.append(dict(group=group, glyphs=len(items), gain_bits=float(1000*difference)))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return data | dict(expected_hits=float(total), summary=sampler(grouped, seed)["summary"],
                       scored_groups=len(grouped))


def decision(stats):
    if all(s["mean"] > 10 and s["low"] > 0 for s in stats):
        return "EXCESS"
    if all(s["mean"] < -10 and s["high"] < 0 for s in stats):
        return "DEFICIT"
    if all(s["low"] >= -10 and s["high"] <= 10 for s in stats):
        return "SMALL_RESIDUAL"
    return "UNRESOLVED"


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    past = base.load("data/metadata/E1456_exposure_and_closure.json")["auditor"]["views"]
    views = {}
    for view in base.VIEWS:
        frame = read(previous.prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        data = prepare(frame, audit)
        support = data["support"]
        for key, old in (("lines", "lines"), ("boundaries", "boundaries"),
                         ("opportunities", "unequal_by_one"), ("hits", "eligible")):
            assert support[key] == past[view]["support"][old]
        views[view] = data
    if not all(v["passes"] for v in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    views = {v: score(data, audit, 1457000+i) for i, (v, data) in enumerate(views.items())}
    return dict(views=views, outcome=decision([v["summary"] for v in views.values()]))


def selfcheck(audit):
    words = ["zz", "aaa", "aab", "aa", "bb", "aa", "ccc", "aab"]
    assignments = [[words[0], *p, words[-1]] for p in permutations(words[1:-1])
                   if list(map(len, p)) == list(map(len, words[1:-1]))]
    actual = list(pairs(words, audit))
    assert [r[0] for r in actual] == [0, 2, 5]
    assert [r[1] for r in actual] == [False, True, False]
    for i, _, n, d in actual:
        count = sum(previous.inserted(*sorted(a[i:i+2], key=len), not audit) is not None for a in assignments)
        assert Fraction(n, d) == Fraction(count, len(assignments))
    assert list(pairs(["a", "aa"], audit)) == [[0, True, 1, 1]]
    assert list(pairs(["a", "ab", "abb"], audit)) == [[0, True, 1, 1], [1, True, 1, 1]]
    assert not list(pairs(["a"], audit))
    assert decision([dict(mean=12, low=2, high=22)]*2) == "EXCESS"
    assert decision([dict(mean=-12, low=-22, high=-2)]*2) == "DEFICIT"
    assert decision([dict(mean=0, low=-9, high=9)]*2) == "SMALL_RESIDUAL"
    assert decision([dict(mean=0, low=-12, high=9)]*2) == "UNRESOLVED"
    rows = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5,
                 boundaries=63, pairs=[[63, False, 124, 521]]*12) for i in range(1700)]
    fixture = dict(views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(fixture)
    assert len(raw)+32768 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == fixture
    return len(raw)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == previous.sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: exact labeled shuffle oracle and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "insertion adjacency")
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
