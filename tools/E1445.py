"""Transfer the agreement-trained y cue to each witness's native complement."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1444 as aligned

prior, base, archive = aligned.prior, aligned.base, aligned.archive
OUT = "results/E1445"
REG = "data/metadata/E1445_registration.json"
CAP = aligned.CAP


def sources():
    seal = base.load("data/metadata/E1444_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {phase: s | seal[phase]["outputs"] for phase, s in aligned.sources().items()}


def forecast(table, cell, y, q, audit):
    baseline, own, _ = prior.probabilities(table, cell, (y, y), q, audit)
    return prior.prior.log_ratio(own, baseline, audit)


def train(frames, old, audit):
    records, events = aligned.prepare(frames, audit)
    expected = []
    for old_row in old["records"]:
        row = old_row.copy()
        if "targets" in row:
            row["targets"] = [t[:8] for t in row["targets"]]
        expected.append(row)
    assert records == expected
    assert all(y[0] == y[1] and q[0] == q[1] for _, _, _, y, q in events)
    fitted = prior.tables([(r, item[0], cell, y, q[0]) for r, item, cell, y, q in events], audit)
    for row, old_row in zip(records, old["records"], strict=True):
        for t, previous in zip(row.get("targets", []), old_row.get("targets", []), strict=True):
            _, x, y, role, cue, _, q, _ = t
            gain = forecast(fitted[row["fold"]], (x, y, role), cue, q, audit)
            base.near([[gain, gain, 0.]]*2, previous[8:], "E1444 original score vectors")
    return {row["locus"]: row for row in records}, fitted, len(events)


def complement(frame, selected, audit):
    records, events = [], []
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        reference = selected[row["locus"]]
        accepted = {t[0] for t in reference.get("targets", [])}
        why = reference["status"] if reference["status"] != "SAME_COUNT" else "LOCAL_MISMATCH"
        row.update(reason=why, agreement=len(accepted))
        words = line["line"].split(" ")
        rejected = []
        for i in range(1, len(words)):
            if i in accepted:
                continue
            left, right, y, q = aligned.mask(words[i-1], words[i], audit)
            if not left or not right:
                rejected.append(i)
                continue
            role = "last" if i == len(words)-1 else "second" if i == 1 else "inner"
            cell = min(5, len(left)), min(5, len(right)), role
            events.append((row, i, cell, y, q))
        row["empty"] = rejected
    return records, events


def support_counts(table, cell):
    return [table[0][cell, 0, y] for y in (False, True)]


def analyze(frame, selected, fitted, agreement_count, audit, seed):
    records, events = complement(frame, selected, audit)
    assert sum(r["agreement"] for r in records) == agreement_count
    assert sum(r["K"]-1 for r in frame) == agreement_count+len(events)+sum(len(r["empty"]) for r in records)
    groups, reasons = defaultdict(list), defaultdict(Counter)
    values = defaultdict(list)
    positive = 0
    for row in records:
        reasons[row["reason"]]["empty"] += len(row["empty"])
    for row, i, cell, y, q in events:
        why = row["reason"]
        reasons[why]["eligible"] += 1
        table = fitted[row["fold"]]
        counts = support_counts(table, cell)
        item = [i, *cell, y, q, counts]
        row.setdefault("complement", []).append(item)
        if min(counts) < 5:
            continue
        gain = forecast(table, cell, y, q, audit)
        item.append(gain)
        groups[row["group"]].append(gain)
        values[why].append(gain)
        reasons[why]["supported"] += 1
        positive += q
    covered = sum(map(len, groups.values()))
    support = dict(agreement=agreement_count, eligible=len(events), covered=covered, covered_groups=len(groups),
                   positives=positive, negatives=covered-positive)
    passes = covered >= 200 and len(groups) >= 15 and min(positive, covered-positive) >= 30
    details = {k: dict(v) | ({"pooled": prior.group_total(values[k])/len(values[k])} if values[k] else {})
               for k, v in sorted(reasons.items())}
    data = dict(records=records, support=support, passes=passes, reasons=details)
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = sampler([dict(group=g, glyphs=len(rows), gain_bits=prior.group_total(rows))
                       for g, rows in sorted(groups.items())], seed)["summary"]
    return data | dict(summary=summary)


def evaluate(read, phase, audit):
    old = read(f"results/E1444/{phase}.json.gz")
    assert old["outcome"] == dict(full="CROSS_GAIN", discordant="UNASSESSABLE_SUPPORT")
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    frames = []
    for view in base.VIEWS:
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        frames.append(frame)
    selected, fitted, count = train(frames, old, audit)
    views = {view: analyze(frame, selected, fitted, count, audit, 1445000+i)
             for i, (view, frame) in enumerate(zip(base.VIEWS, frames, strict=True))}
    if not all(d["passes"] for d in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    stats = [d["summary"] for d in views.values()]
    if all(s["mean"] > .01 and s["low"] > 0 for s in stats):
        outcome = "TRANSPORT_GAIN"
    elif all(s["mean"] < -.01 and s["high"] < 0 for s in stats):
        outcome = "TRANSPORT_LOSS"
    elif all(s["low"] >= -.02 and s["high"] <= .02 for s in stats):
        outcome = "SMALL_GAP"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    aligned.selfcheck(audit)
    row = dict(locus="a", group="g", fold=0, page="p", source_index=1, line="ay qor y q od")
    selected = {"a": dict(status="SAME_COUNT", targets=[[1]])}
    records, events = complement([row], selected, audit)
    assert records[0]["agreement"] == 1 and records[0]["empty"] == [3]
    assert [event[1] for event in events] == [2, 4]
    assert records[0]["reason"] == "LOCAL_MISMATCH"
    cell = events[0][2]
    donors = [(dict(fold=0), 0, cell, (False, False), False)]+[
        (dict(fold=1), 0, cell, (y, y), y) for y in (False, True) for _ in range(5)]
    fitted = prior.tables(donors, audit)
    assert support_counts(fitted[0], cell) == [5, 5] and support_counts(fitted[1], cell) == [1, 0]
    assert forecast(fitted[0], cell, True, True, audit) > 0


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: complement partition, empty remainders and off-fold support checked")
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
            base.near(result, base.readgz(p), "agreement complement transport")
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
