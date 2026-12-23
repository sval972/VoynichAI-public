"""Score a persistent versus redraw q-onset profile within lines."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from itertools import accumulate, product
import json
from math import fsum, log2, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1457 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1459"
REG = "data/metadata/E1459_registration.json"
CAP = prior.CAP
METRICS = ("redraw_persist", "redraw_iid", "persist_iid")


def prepare(frame):
    prepared = []
    for line in frame:
        words = line["line"].split(" ")
        targets = [(i, (w[1], min(len(w), 6), words[i-1].endswith("y"), 2*i < len(words)), w.startswith("q"))
                   for i, w in enumerate(words[1:-1], 1) if len(w) >= 2]
        positions = [i for i, _, _ in targets]
        splits = [k for k in range(2, len(positions)-1)
                  for _ in range(positions[k]-positions[k-1])]
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        row.update(target_count=len(targets), skipped_short=len(words)-2-len(targets), splits=splits)
        prepared.append((row, targets))
    return prepared


def counts(events):
    total, positives = Counter(), Counter()
    for _, context, label in events:
        for length in range(len(context)+1):
            key = context[:length]
            total[key] += 1
            positives[key] += label
    return total, positives


def fits(prepared, audit):
    if not audit:
        return [counts(e for row, targets in prepared if row["fold"] != f for e in targets) for f in range(5)]
    buckets = [[] for _ in range(5)]
    for row, targets in prepared:
        buckets[row["fold"]].extend(targets)
    whole = counts(e for bucket in buckets for e in bucket)
    return [tuple(a-b for a, b in zip(whole, counts(bucket), strict=True)) for bucket in buckets]


def probability(table, context, audit):
    total, q = table
    ratio = Fraction if audit else lambda n, d: n/d
    p = ratio(2*q[()]+1, 2*total[()]+2)
    for length in range(1, len(context)+1):
        key = context[:length]
        p = (q[key]+16*p)/(total[key]+16)
    return p


def likelihoods(probabilities, labels, splits, audit):
    deltas = [p*(1-p) for p in probabilities]
    columns = [[p+tilt*d if y else 1-p-tilt*d for p, d, y in zip(probabilities, deltas, labels, strict=True)]
               for tilt in (0, 1, -1)]
    iid, high, low = columns
    if audit:
        persist = (prod(high)+prod(low))/2
        redraw = sum((prod(high[:k])+prod(low[:k]))*(prod(high[k:])+prod(low[k:]))/4 for k in splits)/len(splits)
        return [log2(x.numerator)-log2(x.denominator) for x in (prod(iid), persist, redraw)]

    def logmean(logs):
        largest = max(logs)
        return largest+log2(fsum(2**(x-largest) for x in logs)/len(logs))

    high, low = [log2(x) for x in high], [log2(x) for x in low]
    h, l = list(accumulate(high, initial=0.0)), list(accumulate(low, initial=0.0))
    hh, ll = list(accumulate(reversed(high), initial=0.0)), list(accumulate(reversed(low), initial=0.0))
    n = len(labels)
    persist = logmean((h[-1], l[-1]))
    redraw = logmean([logmean((h[k], l[k]))+logmean((hh[n-k], ll[n-k])) for k in splits])
    return [fsum(map(log2, iid)), persist, redraw]


def support(prepared):
    admitted = [(row, targets) for row, targets in prepared if row["splits"]]
    return dict(lines=len(prepared), targets=sum(len(t) for _, t in prepared), scored_lines=len(admitted),
                scored_groups=len({r["group"] for r, _ in admitted}), scored_targets=sum(len(t) for _, t in admitted),
                q_targets=sum(y for _, targets in admitted for _, _, y in targets),
                gaps=sum(len(r["splits"]) for r, _ in admitted))


def score(prepared, data, audit, seed):
    tables = fits(prepared, audit)
    groups = defaultdict(list)
    for row, targets in prepared:
        if not row["splits"]:
            continue
        table = tables[row["fold"]]
        probabilities = [probability(table, context, audit) for _, context, _ in targets]
        labels = [y for _, _, y in targets]
        iid, persist, redraw = likelihoods(probabilities, labels, row["splits"], audit)
        row["events"] = [[i, label, float(p)] for (i, _, label), p in zip(targets, probabilities, strict=True)]
        row["logp"] = [iid, persist, redraw]
        groups[row["group"]].append((len(targets), (redraw-persist, redraw-iid, persist-iid)))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, name in enumerate(METRICS):
        rows = []
        for group, values in sorted(groups.items()):
            n = sum(n for n, _ in values)
            gain = fsum(v[i] for _, v in values)
            rows.append(dict(group=group, glyphs=n, gain_bits=0.0 if abs(gain) <= n*1e-12 else gain))
        summaries[name] = sampler(rows, seed)["summary"]
    return data | dict(summaries=summaries)


def decision(stats):
    def wins(key):
        return all(s[key]["mean"] > .005 and s[key]["low"] > 0 for s in stats)

    def loses(key):
        return all(s[key]["mean"] < -.005 and s[key]["high"] < 0 for s in stats)

    if wins("redraw_persist") and wins("redraw_iid"):
        return "REDRAW_ADVANTAGE"
    if loses("redraw_persist") and wins("persist_iid"):
        return "PERSIST_ADVANTAGE"
    if loses("redraw_iid") and loses("persist_iid"):
        return "INDEPENDENT_ADVANTAGE"
    return "UNRESOLVED"


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views, prepared = {}, {}
    for view in base.VIEWS:
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[view] = prepare(frame)
        s = support(prepared[view])
        views[view] = dict(records=[row for row, _ in prepared[view]], support=s,
                           passes=s["scored_lines"] >= 100 and s["scored_groups"] >= 15 and s["q_targets"] >= 60)
    if not all(v["passes"] for v in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    views = {v: score(prepared[v], d, audit, 1459000+i) for i, (v, d) in enumerate(views.items())}
    return dict(views=views, outcome=decision([v["summaries"] for v in views.values()]))


def selfcheck(audit):
    probabilities = [Fraction(1, 5), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(3, 5)]
    inputs = probabilities if audit else list(map(float, probabilities))
    rows = [(y, [2**x for x in likelihoods(inputs, y, [2, 2, 3], audit)])
            for y in product((False, True), repeat=len(inputs))]
    assert all(abs(fsum(v[i] for _, v in rows)-1) < 1e-12 for i in range(3))
    for j, p in enumerate(inputs):
        assert all(abs(fsum(v[i] for y, v in rows if y[j])-p) < 1e-12 for i in range(3))
    all_q = (True,)*len(inputs)
    x = likelihoods(inputs, all_q, [2, 2, 3], audit)
    other_inputs = list(map(float, probabilities)) if audit else probabilities
    assert all(abs(a-b) < 1e-12 for a, b in zip(x, likelihoods(other_inputs, all_q, [2, 2, 3], not audit)))
    assert x[1] > x[2] > x[0]
    fixture = dict(source_index=1, locus="l", page="p", group="g", fold=0, line="o qo oy a qo qo y")
    prepared = prepare([fixture])
    assert prepared[0][0]["splits"] == [2, 2]
    assert [e[0] for e in prepared[0][1]] == [1, 2, 4, 5]
    assert fits(prepared, audit) == fits(prepared, not audit)
    records = [dict(source_index=i, locus="l"*152, page="p"*16, group="g"*16, fold=i % 5,
                    splits=list(range(2, 16)), events=[[j, False, .12345678912345678] for j in range(16)],
                    logp=[-3.12345678912345678]*3) for i in range(1700)]
    full = dict(views={v: dict(records=records) for v in base.VIEWS})
    raw = encode(full)
    assert len(raw)+32768 < CAP and json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == full
    return len(raw)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == prior.previous.sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: binary mixture normalization and equal marginals and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "within-line q-profile comparison")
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
