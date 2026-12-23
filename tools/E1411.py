"""Compare equal-distance one-substitution donors in strict TRAIN interiors."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum, log2, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1404 as corpus

base, archive = corpus.base, corpus.archive
OUT = "results/E1411"
REG = "data/metadata/E1411_registration.json"
CAP = corpus.CAP
METRICS = ("left_symmetric", "left_right", "right_symmetric", "symmetric_base")


def sources():
    known = base.load("data/metadata/E1393_registration.json")["sources"]
    return {p: known[p] for p in (corpus.frame_path(v) for v in base.VIEWS)}


def donor_distance(words, i):
    for d in (1, 2):
        if 0 <= i-d and i+d < len(words) and len(words[i-d]) == len(words[i]) == len(words[i+d]):
            return d
    return None


def substitution(target, donor, audit):
    assert len(target) == len(donor)
    if audit:
        return len({i for i, c in enumerate(target) if donor[i] != c}) == 1
    return sum(a != b for a, b in zip(target, donor, strict=True)) == 1


def prepare(frame, audit):
    records, targets, fitting = [], [], []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        words = line["line"].split(" ")[2:-1]
        fitting.extend((row["fold"], w) for w in words)
        for i, word in enumerate(words):
            if len(word) < 2:
                continue
            d = donor_distance(words, i)
            if d is None:
                continue
            left = substitution(word, words[i-d], audit)
            right = substitution(word, words[i+d], audit)
            row.setdefault("opportunities", []).append([i+2, d, len(word), left, right])
            targets.append((row, i+2, word, left, right))
    informative = [r for r, _, _, l, h in targets if l != h]
    groups = len({r["group"] for r, *_ in targets})
    hit_groups = len({r["group"] for r in informative})
    support = dict(lines=len(records), targets=len(targets), groups=groups,
                   informative=len(informative), informative_groups=hit_groups,
                   left_only=sum(l and not h for _, _, _, l, h in targets),
                   right_only=sum(h and not l for _, _, _, l, h in targets),
                   both=sum(l and h for _, _, _, l, h in targets),
                   passes=len(targets) >= 100 and groups >= 12 and len(informative) >= 10 and hit_groups >= 6)
    return dict(records=records, support=support), targets, fitting


def counts(words):
    totals, letters = Counter(), Counter()
    for _, word in words:
        totals[len(word)] += 1
        letters.update((len(word), i, ch) for i, ch in enumerate(word))
    return totals, letters


def fit(words, fold, combined, audit):
    if audit:
        excluded = counts((f, w) for f, w in words if f == fold)
        return tuple(a-b for a, b in zip(combined, excluded, strict=True))
    return counts((f, w) for f, w in words if f != fold)


def background(word, table, alphabet, audit):
    totals, letters = table
    den = 2*totals[len(word)] + len(alphabet)
    nums = [2*letters[len(word), i, ch]+1 for i, ch in enumerate(word)]
    if audit:
        return Fraction(prod(nums), den**len(word))
    return prod(n/den for n in nums)


def laws(b, length, alphabet, left, right, audit):
    scale = 8*length*(len(alphabet)-1)
    donor_mass = Fraction(1, scale) if audit else 1/scale
    l, r = 7*b/8 + left*donor_mass, 7*b/8 + right*donor_mass
    return l, (l+r)/2, r


def log_ratio(a, b, audit):
    if audit:
        ratio = a/b
        return log2(ratio.numerator) - log2(ratio.denominator)
    return log2(a) - log2(b)


def score(data, targets, words, audit, seed):
    groups = defaultdict(list)
    combined = counts(words) if audit else None
    for fold in range(5):
        table = fit(words, fold, combined, audit)
        for row, index, word, left, right in targets:
            if row["fold"] != fold:
                continue
            b = background(word, table, base.ALPHABET, audit)
            l, m, r = laws(b, len(word), base.ALPHABET, left, right, audit)
            deltas = [log_ratio(a, z, audit) for a, z in ((l,m), (l,r), (r,m), (m,b))]
            row.setdefault("scores", []).append([index, *deltas])
            groups[row["group"]].append(deltas)
    assert sum(map(len, groups.values())) == len(targets)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = {m: sampler([dict(group=g, glyphs=len(rows), gain_bits=fsum(r[i] for r in rows))
                           for g, rows in sorted(groups.items())], seed)["summary"]
               for i, m in enumerate(METRICS)}
    return data | dict(summaries=summary)


def decision(stats):
    if all(s[m]["mean"] > .01 and s[m]["low"] > 0 for s in stats for m in ("left_symmetric","left_right")):
        return "PRECEDING_ADVANTAGE"
    if all(s["right_symmetric"]["mean"] > .01 and s["right_symmetric"]["low"] > 0
           and s["left_right"]["mean"] < -.01 and s["left_right"]["high"] < 0 for s in stats):
        return "FOLLOWING_ADVANTAGE"
    return "UNRESOLVED"


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[v] = prepare(frame, audit)
    if not all(d["support"]["passes"] for d, _, _ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: d for v, (d, _, _) in prepared.items()})
    views = {v: score(d, t, w, audit, 1411000+i) for i, (v, (d, t, w)) in enumerate(prepared.items())}
    return dict(outcome=decision([d["summaries"] for d in views.values()]), views=views)


def selfcheck(audit):
    assert donor_distance(["aa", "b", "aa", "b", "aa"], 2) == 2
    assert donor_distance(["aa", "ab", "ba"], 1) == 1
    assert donor_distance(["aa", "b", "ba"], 1) is None
    words = [(0, "aa"), (1, "bb")]
    table = fit(words, 0, counts(words), audit)
    assert table[0][2] == 1 and not table[1][2, 0, "a"]
    totals = []
    for word in ("aa", "ab", "ba", "bb"):
        b = background(word, table, "ab", audit)
        totals.append(laws(b, 2, "ab", substitution(word, "aa", audit), substitution(word, "ab", audit), audit))
    assert all(abs(float(sum(col))-1) < 1e-12 for col in zip(*totals, strict=True))
    row = dict(source_index=1, locus="l", page="p", group="g", fold=0, line="x x aa ab aa x")
    data, targets, _ = prepare([row], audit)
    assert len(targets) == 1 and data["support"]["both"] == 1


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed == sources() and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: matching, normalization and fold isolation verified")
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
            base.near(result, base.readgz(p), "matched local donor forecasts")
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
