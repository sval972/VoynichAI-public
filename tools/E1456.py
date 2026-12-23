"""Compare conditional insertion sites under a shared spelling law."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1377 as spelling, E1448 as runtime

prior, base, archive, encode = runtime.prior, runtime.base, runtime.archive, runtime.encode
OUT = "results/E1456"
REG = "data/metadata/E1456_registration.json"
CAP = runtime.CAP
sources = runtime.sources
METRICS = ("edge_base", "inner_base", "edge_inner")
ROLES = ("first", "inner", "last")


def inserted(short, long, audit):
    if audit:
        extra = Counter(long)-Counter(short)
        if extra.total() != 1 or Counter(short)-Counter(long):
            return None
        u = next(iter(extra))
        return u if any(short[:i]+u+short[i:] == long for i in range(len(short)+1)) else None
    hits = {u for i, u in enumerate(long) if long[:i]+long[i+1:] == short}
    assert len(hits) <= 1
    return next(iter(hits), None)


def sites(short, glyph, audit):
    labels = [short[:i]+glyph+short[i:] for i in range(len(short)+1)]
    if audit:
        return {w: [i for i, u in enumerate(w) if u == glyph and w[:i]+w[i+1:] == short]
                for w in sorted(set(labels))}
    result = defaultdict(list)
    for i, w in enumerate(labels):
        result[w].append(i)
    return dict(result)


def word_role(i, n):
    return ROLES[0] if i == 0 else ROLES[2] if i == n-1 else ROLES[1]


def prepare(frame, audit):
    records, events = [], []
    words_by_fold = defaultdict(Counter)
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        words = line["line"].split(" ")
        row.update(boundaries=len(words)-1, unequal_by_one=0)
        for i, w in enumerate(words):
            words_by_fold[row["fold"], word_role(i, len(words))][w] += 1
        for i, (a, b) in enumerate(zip(words, words[1:])):
            if abs(len(a)-len(b)) != 1:
                continue
            row["unequal_by_one"] += 1
            left_short = len(a) < len(b)
            short, long = (a, b) if left_short else (b, a)
            glyph = inserted(short, long, audit)
            if glyph is not None:
                role = word_role(i+int(left_short), len(words))
                events.append((row, i, left_short, role, short, long, glyph))
    return records, events, words_by_fold


def models(words_by_fold, audit):
    totals = {r: sum((words_by_fold[f, r] for f in range(5)), Counter()) for r in ROLES} if audit else None
    result = {}
    for f in range(5):
        for r in ROLES:
            counts = totals[r]-words_by_fold[f, r] if audit else sum(
                (words_by_fold[j, r] for j in range(5) if j != f), Counter())
            result[f, r] = spelling.language_model(counts, base.ALPHABET, audit)
    return result


def law(alternatives, n, weights):
    weighted = {}
    for w, choices in alternatives.items():
        edge = sum(i in (0, n) for i in choices)
        k = len(choices)
        p = weights[w]
        weighted[w] = (p*k, p*(k+edge), p*(2*k-edge))
    totals = list(map(sum, zip(*weighted.values(), strict=True)))
    return {w: [p/total for p, total in zip(v, totals, strict=True)] for w, v in weighted.items()}


def analyze(frame, audit, seed):
    records, events, counts = prepare(frame, audit)
    fitted = models(counts, audit)
    groups, kinds, role_counts = defaultdict(list), Counter(), Counter()
    for row, i, left_short, role, short, long, glyph in events:
        alternatives = sites(short, glyph, audit)
        n = len(short)
        masks = alternatives[long]
        edges = sum(j in (0, n) for j in masks)
        kinds["edge_only" if edges == len(masks) else "interior_only" if edges == 0 else "ambiguous"] += 1
        role_counts[role] += 1
        fractions = {Fraction(sum(j in (0, n) for j in choices), len(choices)) for choices in alternatives.values()}
        informative = len(fractions) > 1
        item = [i, left_short, role, n, glyph, masks, len(alternatives), informative]
        row.setdefault("targets", []).append(item)
        if not informative:
            continue
        model = fitted[row["fold"], role]
        weights = {w: spelling.spell(model, w, audit) for w in alternatives}
        baseline, edge, inner = law(alternatives, n, weights)[long]
        score = [prior.prior.log_ratio(p, q, audit) for p, q in ((edge, baseline), (inner, baseline), (edge, inner))]
        assert abs(score[0]-score[1]-score[2]) < 1e-12
        item.append(score)
        groups[row["group"]].append(score)
    support = dict(lines=len(frame), boundaries=sum(r["boundaries"] for r in records),
                   unequal_by_one=sum(r["unequal_by_one"] for r in records), eligible=len(events),
                   informative=sum(map(len, groups.values())), informative_groups=len(groups),
                   sites=dict(kinds), roles=dict(role_counts))
    passes = support["informative"] >= 40 and len(groups) >= 12
    data = dict(records=records, support=support, passes=passes)
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([dict(group=g, glyphs=len(rows), gain_bits=prior.group_total([r[i] for r in rows]))
                             for g, rows in sorted(groups.items())], seed)["summary"]
                 for i, m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, audit, 1456000+i)
    if not all(d["passes"] for d in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    stats = [d["summaries"] for d in views.values()]

    def wins(m):
        return all(s[m]["mean"] > .02 and s[m]["low"] > 0 for s in stats)

    def loses(m):
        return all(s[m]["mean"] < -.02 and s[m]["high"] < 0 for s in stats)

    if wins("edge_base") and wins("edge_inner"):
        outcome = "EDGE_GAIN"
    elif wins("inner_base") and loses("edge_inner"):
        outcome = "INNER_GAIN"
    elif loses("edge_base") and loses("inner_base"):
        outcome = "BASE_GAIN"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def envelope():
    rows = [dict(source_index=100000000+i, locus="l"*152+str(i), page="p"*16, group="g"*16, fold=i % 5,
                 boundaries=63, unequal_by_one=63,
                 targets=[[63, False, "inner", 63, "y", [61, 62, 63], 63, True, [-.12345678912345678]*3]]*10)
            for i in range(1300)]
    fixture = dict(outcome="UNASSESSABLE_SUPPORT", views={v: dict(records=rows) for v in base.VIEWS})
    raw = encode(fixture)
    assert len(raw)+32768 < CAP and gzip.decompress(gzip.compress(raw, mtime=0)) == raw
    assert json.loads(raw) == fixture
    return len(raw)


def selfcheck(audit):
    assert inserted("ab", "aab", audit) == "a"
    assert inserted("ab", "abc", audit) == "c"
    assert inserted("ab", "cba", audit) is None
    a = sites("ab", "a", audit)
    assert a == {"aab": [0, 1], "aba": [2]}
    p = law(a, 2, {w: Fraction(1) for w in a})
    assert p["aab"] == [Fraction(2, 3), Fraction(3, 5), Fraction(3, 4)]
    assert all(sum(col) == 1 for col in zip(*p.values(), strict=True))
    assert sites("aaa", "a", audit) == {"aaaa": [0, 1, 2, 3]}
    counts = Counter({"aab": 3, "aba": 1, "ba": 2})
    model = spelling.language_model(counts, base.ALPHABET, audit)
    peer = spelling.language_model(counts, base.ALPHABET, not audit)
    assert all(spelling.spell(model, w, audit) == spelling.spell(peer, w, not audit) for w in a)
    return envelope()


def main(audit, preflight):
    qualified_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert qualified_bytes == reg["owned_archive_bytes"]
    if preflight:
        print(f"{phase}: insertion ambiguity, spelling parity and archive envelope checked, owned archive {qualified_bytes:,} bytes")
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
            base.near(result, base.readgz(p), "adjacent insertion site forecast")
        output = f"{OUT}/{phase}.json.gz"
        raw = encode(result)
        assert len(raw) < CAP, f"result archive size {len(raw)} exceeds cap {CAP}"
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        views = {v: {k: val for k, val in d.items() if k not in ("records", "donor_sizes")}
                 for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, archive_bytes=len(raw), sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",
                   dict(error_type=type(error).__name__, error=str(error),
                        sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
