"""Compare folio-side terminal donors against equal nonlocal exposure."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from heapq import nsmallest
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1413 as memory

base, archive = memory.base, memory.archive
OUT = "results/E1414"
REG = "data/metadata/E1414_registration.json"
CAP = memory.CAP
PREVIOUS_CLOSURE = "data/metadata/E1413_exposure_and_closure.json"
METRICS = ("side_base", "nonlocal_base", "side_nonlocal")


def ranked(event, view):
    row, i, *_ = event
    sid = row["source_index"]
    return sha256(f"{view}:{sid}:{i}".encode()).digest(), sid, i


def pool_draw(event, side, other, ranks, audit):
    row, _, _, prefix, _ = event
    local = [e for e in side if e[0]["source_index"] != row["source_index"] and e[3] != prefix]
    remote = [e for e in other if e[0]["group"] != row["group"] and e[3] != prefix]
    k = min(8, len(local), len(remote))
    if not k:
        return Counter(), Counter()

    def rank(e):
        return ranks[e[0]["source_index"], e[1]]

    samples = [nsmallest(k, pool, key=rank) if audit else sorted(pool, key=rank)[:k] for pool in (local, remote)]
    return tuple(Counter(e[4] for e in sample) for sample in samples)


def prepare(frame, view, audit):
    sides, folds = defaultdict(list), defaultdict(list)
    records, events = [], []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        for i, word in enumerate(line["line"].split(" ")[2:-1], 2):
            if len(word) >= 4:
                address = (len(word), word[-3:-1])
                event = (row, i, address, word[:-1], word[-1])
                events.append(event)
                sides[row["group"], row["page"], address].append(event)
                folds[row["fold"], address].append(event)
    ranks = {(e[0]["source_index"], e[1]): ranked(e, view) for e in events}
    matched_groups, active_groups = set(), set()
    matched, active = 0, 0
    panel = []
    for e in events:
        row, i, address, _, _ = e
        local, remote = pool_draw(e, sides[row["group"], row["page"], address],
                                  folds[row["fold"], address], ranks, audit)
        k = local.total()
        assert k == remote.total()
        different = local != remote
        if k:
            matched += 1
            matched_groups.add(row["group"])
        if different:
            active += 1
            active_groups.add(row["group"])
        row.setdefault("targets", []).append([i, k, different])
        panel.append((e, local, remote))
    support = dict(lines=len(records), eligible=len(events), matched=matched,
                   fallback=len(events)-matched, matched_groups=len(matched_groups),
                   different=active, different_groups=len(active_groups),
                   passes=matched >= 500 and len(matched_groups) >= 20 and active >= 100 and len(active_groups) >= 12)
    return dict(records=records, support=support), events, panel


def probabilities(table, address, emission, local, remote, alphabet, audit):
    totals, outcomes = table
    ratio = Fraction if audit else lambda n, d: n/d
    b = ratio(2*outcomes[address, emission]+1, 2*totals[address]+len(alphabet))
    if not local:
        return b, b, b
    return b, *((7*b+ratio(d[emission], d.total()))/8 for d in (local, remote))


def score(data, events, panel, audit, seed):
    groups = defaultdict(list)
    combined = memory.counts(events) if audit else None
    for fold in range(5):
        table = memory.fitting(events, fold, combined, audit)
        for (row, i, address, _, emission), local, remote in panel:
            if row["fold"] != fold:
                continue
            b, s, n = probabilities(table, address, emission, local, remote, base.ALPHABET, audit)
            gains = [memory.previous.log_ratio(x, y, audit) for x, y in ((s,b), (n,b), (s,n))]
            assert abs(gains[0]-gains[1]-gains[2]) < 1e-12
            row.setdefault("scores", []).append([i, *gains])
            groups[row["group"]].append(gains)
    assert sum(map(len, groups.values())) == len(events)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([dict(group=g, glyphs=len(rows), gain_bits=fsum(r[i] for r in rows))
                             for g, rows in sorted(groups.items())], seed)["summary"]
                 for i, m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def decision(stats):
    if all(s[m]["mean"] > .01 and s[m]["low"] > 0 for s in stats for m in ("side_base", "side_nonlocal")):
        return "SIDE_GAIN"
    if all(s["nonlocal_base"]["mean"] > .01 and s["nonlocal_base"]["low"] > 0
           and s["side_nonlocal"]["mean"] < -.01 and s["side_nonlocal"]["high"] < 0 for s in stats):
        return "NONLOCAL_GAIN"
    if all(s["side_nonlocal"]["low"] >= -.01 and s["side_nonlocal"]["high"] <= .01 for s in stats):
        return "SMALL_SIDE_GAP"
    return "UNRESOLVED"


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    previous = base.load(PREVIOUS_CLOSURE)
    assert previous["closed"] and previous["auditor"]["status"] == "AUDIT_PASS"
    prepared = {}
    for v in base.VIEWS:
        frame = read(memory.previous.corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[v] = prepare(frame, v, audit)
        old_support = previous["auditor"]["views"][v]["support"]
        assert all(prepared[v][0]["support"][k] == old_support[k] for k in ("lines", "eligible"))
    if not all(d["support"]["passes"] for d, _, _ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: d for v, (d, _, _) in prepared.items()})
    views = {v: score(d, e, p, audit, 1414000+i) for i, (v, (d, e, p)) in enumerate(prepared.items())}
    return dict(outcome=decision([d["summaries"] for d in views.values()]), views=views)


def selfcheck(audit):
    first = dict(source_index=1, locus="l1", page="p", group="g", fold=0, line="a a aabe babe a")
    second = first | dict(source_index=2, locus="l2", line="a a cabf aabe a")
    third = first | dict(source_index=3, locus="l3", page="q", group="h", line="a a babb dabe a")
    fourth = third | dict(source_index=4, locus="l4", page="r", group="i", fold=1)
    _, events, panel = prepare([first, second, third, fourth], "OWN", audit)
    e, local, remote = panel[0]
    assert local == {"f": 1} and remote.total() == 1
    assert next(item for item in panel if item[0][0]["source_index"] == 4)[1:] == (Counter(), Counter())
    table = memory.fitting(events, 0, memory.counts(events), audit)
    assert table[0][e[2]] == 2
    rows = [probabilities(table, e[2], ch, local, remote, "bef", audit) for ch in "bef"]
    assert all(abs(float(sum(p))-1) < 1e-12 for p in zip(*rows, strict=True))


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed == memory.previous.sources() and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: donor eligibility, equal exposure, fallback and mass verified")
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
            base.near(result, base.readgz(p), "folio terminal donor comparison")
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
