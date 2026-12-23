"""Predict terminal y before q on unseen preceding spelling remainders."""
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1444 as boundary

prior, base, archive = boundary.prior, boundary.base, boundary.archive
OUT = "results/E1448"
REG = "data/metadata/E1448_registration.json"
CAP = boundary.CAP
sources = boundary.sources


def prepare(frame, audit):
    records, events, membership = [], [], defaultdict(int)
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        words = line["line"].split(" ")
        for word in words:
            base_word = boundary.mask(word, "", audit)[0]
            if base_word:
                membership[base_word] |= 1 << row["fold"]
        for i, (left, right) in enumerate(zip(words, words[1:]), 1):
            prefix, suffix, y, q = boundary.mask(left, right, audit)
            if not prefix or not suffix:
                row.setdefault("empty", []).append(i)
                continue
            role = 0 if i == 1 else 1 if i == len(words)-1 else 2
            cell = prefix[-1], min(len(prefix), 5), min(len(suffix), 5), role
            events.append((row, i, cell, (q, q), y, prefix))
    return records, events, membership


def analyze(frame, audit, seed):
    records, events, membership = prepare(frame, audit)
    tables = prior.tables([e[:5] for e in events], audit)
    groups, seen_scores = defaultdict(list), []
    seen_eligible, unseen_eligible = 0, 0
    flags = Counter()
    for row, i, cell, cues, y, prefix in events:
        fold = row["fold"]
        novel = membership[prefix] == 1 << fold
        unseen_eligible += novel
        seen_eligible += not novel
        table = tables[fold]
        counts = [table[0][cell, 0, q] for q in (False, True)]
        item = [i, *cell, y, cues[0], novel, counts]
        row.setdefault("targets", []).append(item)
        if min(counts) < 5:
            continue
        b, with_q, _ = prior.probabilities(table, cell, cues, y, audit)
        gain = prior.prior.log_ratio(with_q, b, audit)
        item.append(gain)
        if novel:
            groups[row["group"]].append(gain)
            flags["y"] += y
            flags["q"] += cues[0]
        else:
            seen_scores.append(gain)
    covered = sum(map(len, groups.values()))
    empty = sum(len(row.get("empty", [])) for row in records)
    assert sum(line["K"]-1 for line in frame) == seen_eligible+unseen_eligible+empty
    support = dict(lines=len(records), empty=empty, novel_eligible=unseen_eligible, novel_covered=covered,
                   novel_groups=len(groups), novel_y=flags["y"], novel_q=flags["q"],
                   seen_eligible=seen_eligible, seen_covered=len(seen_scores))
    passes = (covered >= 200 and len(groups) >= 15 and
              min(flags["y"], flags["q"], covered-flags["y"], covered-flags["q"]) >= 30)
    data = dict(records=records, support=support, passes=passes,
                seen_pooled=prior.group_total(seen_scores)/len(seen_scores) if seen_scores else None)
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = sampler([dict(group=g, glyphs=len(rows), gain_bits=prior.group_total(rows))
                       for g, rows in sorted(groups.items())], seed)["summary"]
    return data | dict(summary=summary)


def evaluate(read, phase, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, audit, 1448000+i)
    if not all(d["passes"] for d in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    stats = [d["summary"] for d in views.values()]
    if all(s["mean"] > .01 and s["low"] > 0 for s in stats):
        outcome = "GENERALIZES"
    elif all(s["mean"] < -.01 and s["high"] < 0 for s in stats):
        outcome = "BASE_GAIN"
    elif all(s["low"] >= -.02 and s["high"] <= .02 for s in stats):
        outcome = "SMALL_GAP"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def encode(result):
    return (json.dumps(result, sort_keys=True, separators=(",", ":"))+"\n").encode("utf8")


def envelope():
    records = [dict(source_index=100000000+i, locus="l"*152+str(i), page="p"*16, group="g"*16,
                    fold=i % 5, targets=[[63, "y", 5, 5, 2, False, False, False, [99999, 99999],
                                          -0.12345678912345678]]*10)
               for i in range(1300)]
    fixture = dict(outcome="UNASSESSABLE_SUPPORT", views={v: dict(records=records) for v in base.VIEWS})
    raw = encode(fixture)
    assert len(raw)+16384 < CAP and gzip.decompress(gzip.compress(raw, mtime=0)) == raw
    assert json.loads(raw) == fixture
    return len(raw)


def selfcheck(audit):
    boundary.selfcheck(audit)
    row = dict(locus="a", group="g", fold=0, page="p", source_index=1, line="aoy qok y", K=3)
    peer = row | dict(locus="b", source_index=2, fold=1, line="ey qak ao")
    records, events, membership = prepare([row, peer], audit)
    assert not any(r.get("empty") for r in records) and len(events) == 4
    assert membership["ao"] == 3 and membership["e"] == 2
    assert events[0][2:] == (("o", 2, 2, 0), (True, True), True, "ao")
    assert prepare([row | dict(line="y q aa")], audit)[0][0]["empty"] == [1]
    t = prior.tables([e[:5] for e in events], audit)[0]
    assert t[0][events[0][2]] == 0 and t[0][events[2][2]] == 1
    return envelope()


def main(audit, preflight):
    qualified_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert qualified_bytes == reg["owned_archive_bytes"]
    if preflight:
        print(f"{phase}: novelty and off-fold checks passed, owned archive {qualified_bytes:,} bytes")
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
            base.near(result, base.readgz(p), "unfamiliar terminal y prediction")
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
