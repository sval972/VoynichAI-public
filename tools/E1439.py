"""Test extra flank signs on matched same-line spacing choices."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from heapq import nsmallest
from itertools import accumulate
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1416 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1439"
REG = "data/metadata/E1439_registration.json"
CAP = prior.CAP


def sources():
    return {phase: prior.prior.sources() for phase in ("producer", "auditor")}


def unspace(line, audit):
    if audit:
        spaces = (j for j, u in enumerate(line) if u == " ")
        return line.replace(" ", ""), {j-i for i, j in enumerate(spaces)}
    words = line.split(" ")
    return "".join(words), set(accumulate(map(len, words[:-1])))


def prepare(frame, view, audit):
    records, events = [], []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        glyphs, cuts = unspace(line["line"], audit)
        pools = defaultdict(lambda: {True: [], False: []})
        count = Counter()
        for i in range(2, len(glyphs)-1):
            cell = glyphs[i-1:i+1], 2*i < len(glyphs)
            context = glyphs[i-2] + glyphs[i+1]
            cut = i in cuts
            count[cut] += 1
            rank = sha256(f"{view}:{row['source_index']}:{i}".encode()).digest()
            pools[cell][cut].append((rank, i, context))
        row["eligible"] = [count[True], count[False]]
        for cell, pools_by_label in sorted(pools.items()):
            true, inside = pools_by_label[True], pools_by_label[False]
            n = min(len(true), len(inside))
            if n:
                selected = [nsmallest(n, p) if audit else sorted(p)[:n] for p in (true, inside)]
                for (_, i, a), (_, j, b) in zip(*selected, strict=True):
                    events.append((row, cell, i, j, a, b))
    return records, events


def count(events):
    spaces, inside = Counter(), Counter()
    for _, cell, _, _, a, b in events:
        spaces[cell, a] += 1
        inside[cell, b] += 1
    return spaces, inside


def fit(events, audit):
    if audit:
        full = count(events)
        held = [count(e for e in events if e[0]["fold"] == fold) for fold in range(5)]
        return [tuple(a-b for a, b in zip(full, part, strict=True)) for part in held]
    return [count(e for e in events if e[0]["fold"] != fold) for fold in range(5)]


def probability(table, cell, a, b, audit):
    spaces, inside = table
    ratio = Fraction if audit else lambda x, y: x/y
    x, y = [ratio(spaces[cell, f]+4, inside[cell, f]+4) for f in (a, b)]
    return x/(x+y)


def analyze(frame, view, audit, seed):
    records, events = prepare(frame, view, audit)
    tables = fit(events, audit)
    groups, informative = defaultdict(list), []
    distinctions = Counter()
    for row, cell, i, j, a, b in events:
        table = tables[row["fold"]]
        sizes = [sum(c[cell, f] for c in table) for f in (a, b)]
        if a != b and min(sizes) >= 3:
            informative.append(row["group"])
        p = probability(table, cell, a, b, audit)
        gain = prior.prior.log_ratio(p, Fraction(1, 2) if audit else .5, audit)
        row.setdefault("matches", []).append([i, j, *cell, a, b, sizes, gain])
        groups[row["group"]].append(gain)
        distinctions["ties" if p == .5 else "correct" if p > .5 else "incorrect"] += 1
    support = dict(choices=len(events), groups=len(groups), informative=len(informative),
                   informative_groups=len(set(informative)), lines=sum("matches" in r for r in records),
                   eligible=[sum(r["eligible"][j] for r in records) for j in range(2)])
    passes = (len(events) >= 100 and len(groups) >= 15 and
              len(informative) >= 60 and len(set(informative)) >= 12)
    data = dict(records=records, support=support, passes=passes, distinctions=dict(distinctions))
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = sampler([dict(group=g, glyphs=len(values), gain_bits=prior.group_total(values))
                       for g, values in sorted(groups.items())], seed)["summary"]
    return data | dict(summary=summary)


def evaluate(read, phase, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, view, audit, 1439000+i)
    if not all(d["passes"] for d in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    stats = [d["summary"] for d in views.values()]
    if all(s["mean"] > .01 and s["low"] > 0 for s in stats):
        outcome = "FLANK_GAIN"
    elif all(s["mean"] < -.01 and s["high"] < 0 for s in stats):
        outcome = "PAIR_GAIN"
    elif all(s["low"] >= -.02 and s["high"] <= .02 for s in stats):
        outcome = "SMALL_GAP"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    assert unspace("ab cd e", audit) == ("abcde", {2, 4})
    line = "xab ctabctab catabtacdabctac"
    raw, cuts = unspace(line, audit)
    frame = [dict(source_index=i, locus=str(i), page=str(i), group=str(i), fold=i, line=line) for i in range(2)]
    _, events = prepare(frame, "owned", audit)
    assert events
    used = defaultdict(set)
    for row, (pair, early), i, j, a, b in events:
        assert i in cuts and j not in cuts and raw[i-1:i+1] == raw[j-1:j+1] == pair
        assert (2*i < len(raw)) == (2*j < len(raw)) == early
        assert not used[row["source_index"]].intersection((i, j))
        used[row["source_index"]].update((i, j))
    tables = fit(events, audit)
    assert tables[0] == count(e for e in events if e[0]["fold"] == 1)
    _, cell, _, _, a, b = events[0]
    table = (Counter({(cell, "xx"): 6}), Counter())
    assert probability(table, cell, "xx", "yy", audit) > .5
    assert probability(table, cell, "xx", "yy", audit) + probability(table, cell, "yy", "xx", audit) == 1
    assert probability(table, cell, "yy", "zz", audit) == .5
    assert probability(tables[0], cell, a, a, audit) == .5


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: gap reconstruction, exclusive pairing and held-fold odds checks passed")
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
            base.near(result, base.readgz(p), "matched gap flank forecast")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        views = {v: {k: val for k, val in d.items() if k not in ("records", "donor_sizes")}
                 for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",
                   dict(error_type=type(error).__name__, error=str(error),
                        sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
