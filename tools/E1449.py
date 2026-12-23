"""Score matched-margin boundary coupling on new pairings of familiar forms."""
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
import gzip
import json
from math import log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1378 as joint, E1448 as previous

boundary, prior, base, archive = previous.boundary, previous.prior, previous.base, previous.archive
OUT = "results/E1449"
REG = "data/metadata/E1449_registration.json"
CAP = previous.CAP
METRICS = ("positive_base", "negative_base", "positive_negative")
sources = previous.sources
encode = previous.encode


def prepare(frame, audit):
    records, events = [], []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        words = line["line"].split(" ")
        for i, (left, right) in enumerate(zip(words, words[1:]), 1):
            a, b, y, q = boundary.mask(left, right, audit)
            if not a or not b:
                row.setdefault("empty", []).append(i)
                continue
            role = 0 if i == 1 else 1 if i == len(words)-1 else 2
            events.append((row, i, role, (a, b), (y, q)))
    return records, events


def keys(side, role, word):
    edge = word[-1] if side == 0 else word[0]
    return (side, role, min(len(word), 5), edge), (side, role, word)


def count(events):
    totals, positives, pairs = Counter(), Counter(), Counter()
    for _, _, role, words, flags in events:
        pairs[words] += 1
        for side, (word, flag) in enumerate(zip(words, flags, strict=True)):
            hierarchy = keys(side, role, word)
            totals.update(hierarchy)
            if flag:
                positives.update(hierarchy)
    return totals, positives, pairs


def fit(events, audit):
    if audit:
        full = count(events)
        held = [count(e for e in events if e[0]["fold"] == fold) for fold in range(5)]
        return [tuple(a-b for a, b in zip(full, part, strict=True)) for part in held]
    return [count(e for e in events if e[0]["fold"] != fold) for fold in range(5)]


def margins(table, words, role):
    n, y, _ = table
    values, counts = [], []
    for side, word in enumerate(words):
        coarse, full = keys(side, role, word)
        prior_p = Fraction(2*y[coarse]+1, 2*n[coarse]+2)
        values.append((y[full]+8*prior_p)/(n[full]+8))
        counts.append(n[full])
    return tuple(values), counts


def gain(values, flags, audit, memo):
    if values not in memo:
        with localcontext() as ctx:
            ctx.prec = 55
            u, v = map(joint.dec, values)
            tables = [joint.cells(u, v, Decimal(r), audit) for r in ("1", "2", ".5")]
        memo[values] = tables
    j = 2*int(flags[0])+int(flags[1])
    b, p, n = (log2(t[j]) for t in memo[values])
    return [p-b, n-b, p-n]


def analyze(frame, audit, seed):
    records, events = prepare(frame, audit)
    tables = fit(events, audit)
    groups, stats, outcomes, memo = defaultdict(list), Counter(), Counter(), {}
    for row, i, role, words, flags in events:
        table = tables[row["fold"]]
        n, _, pair_counts = table
        familiar = [n[keys(side, role, word)[1]] for side, word in enumerate(words)]
        paired = pair_counts[words]
        item = [i, role, *flags, familiar, paired]
        row.setdefault("targets", []).append(item)
        if min(familiar) < 3:
            stats["unsupported_individuals"] += 1
            continue
        if paired:
            stats["previously_paired"] += 1
            continue
        values, counts = margins(table, words, role)
        assert counts == familiar
        gains = gain(values, flags, audit, memo)
        item.append(gains)
        groups[row["group"]].append(gains)
        outcomes[flags] += 1
    covered = sum(outcomes.values())
    y = sum(v for flags, v in outcomes.items() if flags[0])
    q = sum(v for flags, v in outcomes.items() if flags[1])
    empty = sum(len(r.get("empty", [])) for r in records)
    assert sum(r["K"]-1 for r in frame) == len(events)+empty
    assert len(events) == covered+stats["unsupported_individuals"]+stats["previously_paired"]
    support = dict(lines=len(frame), empty=empty, eligible=len(events), retained=covered, groups=len(groups),
                   y=y, q=q, both=outcomes[True, True], previously_paired=stats["previously_paired"],
                   unsupported_individuals=stats["unsupported_individuals"])
    passes = covered >= 200 and len(groups) >= 15 and min(y, q, covered-y, covered-q) >= 30
    data = dict(records=records, support=support, passes=passes)
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([
        dict(group=g, glyphs=len(rows), gain_bits=prior.group_total([r[i] for r in rows]))
        for g, rows in sorted(groups.items())], seed)["summary"] for i, m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, audit, 1449000+i)
    if not all(d["passes"] for d in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    stats = [d["summaries"] for d in views.values()]

    def positive(metric):
        return all(s[metric]["mean"] > .01 and s[metric]["low"] > 0 for s in stats)

    def negative(metric):
        return all(s[metric]["mean"] < -.01 and s[metric]["high"] < 0 for s in stats)

    if positive("positive_base") and positive("positive_negative"):
        outcome = "POSITIVE_GAIN"
    elif positive("negative_base") and negative("positive_negative"):
        outcome = "NEGATIVE_GAIN"
    elif negative("positive_base") and negative("negative_base"):
        outcome = "INDEPENDENT_GAIN"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def envelope():
    records = [dict(source_index=100000000+i, locus="l"*152+str(i), page="p"*16, group="g"*16,
                    fold=i % 5, targets=[[63, 2, False, False, [99999, 99999], 0,
                                          [-.12345678912345678]*3]]*10)
               for i in range(1300)]
    fixture = dict(outcome="UNASSESSABLE_SUPPORT", views={v: dict(records=records) for v in base.VIEWS})
    raw = encode(fixture)
    assert len(raw)+16384 < CAP and gzip.decompress(gzip.compress(raw, mtime=0)) == raw
    assert json.loads(raw) == fixture
    return len(raw)


def selfcheck(audit):
    boundary.selfcheck(audit)
    frame = [dict(locus="x", group="g", fold=0, page="p", source_index=1, line="ay qob c")]
    _, projected = prepare(frame, audit)
    assert projected[0][1:] == (1, 0, ("a", "ob"), (True, True))
    others = [(dict(fold=1), 1, 0, ("a", "d"), (False, False)),
              (dict(fold=1), 1, 0, ("c", "ob"), (True, True))]
    table = fit(projected+others, audit)[0]
    values, counts = margins(table, ("a", "ob"), 0)
    assert table[2]["a", "ob"] == 0 and counts == [1, 1]
    score = gain(values, (True, True), audit, {})
    assert score[0] > 0 > score[1] and abs(score[0]-score[1]-score[2]) < 1e-12
    return envelope()


def main(audit, preflight):
    qualified_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert qualified_bytes == reg["owned_archive_bytes"]
    if preflight:
        print(f"{phase}: familiarity, novel pair and matched marginals checked, owned archive {qualified_bytes:,} bytes")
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
            base.near(result, base.readgz(p), "recombined boundary coupling")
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
