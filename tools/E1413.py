"""Compare terminal glyph forecasts at a repeated literal address."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1411 as previous

base, archive = previous.base, previous.archive
OUT = "results/E1413"
REG = "data/metadata/E1413_registration.json"
CAP = previous.CAP
METRICS = ("recent_base", "page_base", "recent_page")


def prepare(frame, audit):
    records, events = [], []
    page_events = defaultdict(list)
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        for i, word in enumerate(line["line"].split(" ")[2:-1], 2):
            if len(word) >= 4:
                address = (len(word), word[-3:-1])
                event = (row, i, address, word[:-1], word[-1])
                events.append(event)
                page_events[row["group"], row["page"], address].append(event)
    page_counts = defaultdict(Counter)
    line_counts = defaultdict(Counter)
    prefix_counts = defaultdict(Counter)
    overlap_counts = defaultdict(Counter)
    if not audit:
        for key, rows in page_events.items():
            for row, _, _, prefix, emission in rows:
                sid = row["source_index"]
                page_counts[key][emission] += 1
                line_counts[key, sid][emission] += 1
                prefix_counts[key, prefix][emission] += 1
                overlap_counts[key, sid, prefix][emission] += 1
    matched, histories = [], defaultdict(list)
    for event in events:
        row, i, address, prefix, emission = event
        sid = row["source_index"]
        page_key = (row["group"], row["page"], address)
        history_key = sid if audit else (sid, address)
        history = histories[history_key]
        recent = next((e for e in reversed(history) if e[2] == address and e[3] != prefix), None)
        history.append(event)
        if recent is None:
            continue
        if audit:
            donors = Counter(e[4] for e in page_events[page_key] if e[0]["source_index"] != sid and e[3] != prefix)
        else:
            donors = (page_counts[page_key] + overlap_counts[page_key, sid, prefix]
                      - line_counts[page_key, sid] - prefix_counts[page_key, prefix])
        if not donors:
            continue
        count = donors.total()
        different = donors[recent[4]] != count
        row.setdefault("targets", []).append([i, recent[1], count, different])
        matched.append((event, recent[4], donors, different))
    groups = {r[0][0]["group"] for r in matched}
    active = [r for r in matched if r[3]]
    active_groups = {r[0][0]["group"] for r in active}
    info = dict(lines=len(records), eligible=len(events), targets=len(matched), groups=len(groups),
                distinct_donors=len(active), distinct_groups=len(active_groups),
                passes=len(matched) >= 75 and len(groups) >= 12 and len(active) >= 25 and len(active_groups) >= 8)
    return dict(records=records, support=info), events, matched


def counts(events):
    totals, outcomes = Counter(), Counter()
    for _, _, address, _, emission in events:
        totals[address] += 1
        outcomes[address, emission] += 1
    return totals, outcomes


def fitting(events, fold, combined, audit):
    if audit:
        held = counts(e for e in events if e[0]["fold"] == fold)
        return tuple(a-b for a, b in zip(combined, held, strict=True))
    return counts(e for e in events if e[0]["fold"] != fold)


def probabilities(table, address, emission, recent, donors, alphabet, audit):
    totals, outcomes = table
    num, den = 2*outcomes[address, emission]+1, 2*totals[address]+len(alphabet)
    ratio = Fraction if audit else lambda n, d: n/d
    baseline = ratio(num, den)
    latest = (7*baseline+int(emission == recent))/8
    page = (7*baseline+ratio(donors[emission], donors.total()))/8
    return baseline, latest, page


def score(data, events, matched, audit, seed):
    combined = counts(events) if audit else None
    groups = defaultdict(list)
    for fold in range(5):
        table = fitting(events, fold, combined, audit)
        for (row, i, address, _, emission), recent, donors, _ in matched:
            if row["fold"] != fold:
                continue
            b, r, p = probabilities(table, address, emission, recent, donors, base.ALPHABET, audit)
            gains = [previous.log_ratio(x, y, audit) for x, y in ((r,b), (p,b), (r,p))]
            assert abs(gains[0]-gains[1]-gains[2]) < 1e-12
            row.setdefault("scores", []).append([i, *gains])
            groups[row["group"]].append(gains)
    assert sum(map(len, groups.values())) == len(matched)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([dict(group=g, glyphs=len(rows), gain_bits=fsum(r[i] for r in rows))
                             for g, rows in sorted(groups.items())], seed)["summary"]
                 for i, m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def decision(stats):
    if all(s[m]["mean"] > .01 and s[m]["low"] > 0 for s in stats for m in ("recent_base", "recent_page")):
        return "RECENT_GAIN"
    if all(s["page_base"]["mean"] > .01 and s["page_base"]["low"] > 0
           and s["recent_page"]["mean"] < -.01 and s["recent_page"]["high"] < 0 for s in stats):
        return "PAGE_GAIN"
    if all(s["recent_base"]["low"] >= -.01 and s["recent_base"]["high"] <= .01 for s in stats):
        return "SMALL_RECENT_GAP"
    return "UNRESOLVED"


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(previous.corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[v] = prepare(frame, audit)
    if not all(d["support"]["passes"] for d, _, _ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: d for v, (d, _, _) in prepared.items()})
    views = {v: score(d, e, m, audit, 1413000+i) for i, (v, (d, e, m)) in enumerate(prepared.items())}
    return dict(outcome=decision([d["summaries"] for d in views.values()]), views=views)


def selfcheck(audit):
    first = dict(source_index=1, locus="l1", page="p", group="g", fold=0, line="a a aabe babe aabf a")
    second = first | dict(source_index=2, locus="l2", line="a a cabf aabf a")
    third = first | dict(source_index=3, locus="l3", page="q", group="h", fold=1, line="a a aabb a")
    _, events, matches = prepare([first, second, third], audit)
    event, recent, donors, different = next(m for m in matches if m[0][0]["source_index"] == 1 and m[0][1] == 4)
    assert recent == "e" and donors == {"f": 1} and different
    table = fitting(events, 0, counts(events), audit)
    assert table[0][event[2]] == 1 and table[1][event[2], "b"] == 1
    all_probabilities = [probabilities(table, event[2], ch, recent, donors, "bef", audit) for ch in "bef"]
    assert all(abs(float(sum(p))-1) < 1e-12 for p in zip(*all_probabilities, strict=True))


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed == previous.sources() and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: recent selection, page exclusions, fold isolation and mass verified")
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
            base.near(result, base.readgz(p), "terminal emission memory")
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
