"""Match wrapped gallows contexts on exact word length and unit offset."""
from collections import Counter, defaultdict
from heapq import nsmallest
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1434 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1435"
REG = "data/metadata/E1435_registration.json"
CAP = prior.CAP
METRICS = ("original_gap", "matched_gap", "matched_background", "gap_reduction")


def sources():
    seal = base.load("data/metadata/E1434_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {phase: prior.prior.inputs.sources() | seal[phase]["outputs"] for phase in ("producer", "auditor")}


def add_shape(events):
    lengths = defaultdict(int)
    for row, w, i, *_ in events:
        word = row["source_index"], w
        lengths[word] = max(lengths[word], i+1)
    # Every unit of a multi-unit word has at least one side event.
    return [(row, w, i, (*key, lengths[row["source_index"], w], i), label, neighbor, rank)
            for row, w, i, key, label, neighbor, rank in events]


def fitted(events, audit):
    needed = sorted({(row["fold"], key, g) for row, _, _, key, (form, g), _, _ in events if form == "wrapped"})
    tables = {}
    for fold in range(5):
        background, pools = defaultdict(Counter), defaultdict(list)
        for row, _, _, key, label, neighbor, rank in events:
            if row["fold"] != fold:
                background[key][neighbor] += 1
                if label[0] != "other":
                    pools[key, label].append((rank, neighbor))
        for f, key, g in needed:
            if f != fold:
                continue
            donors = {label: pools[key, (label, g if label != "bench" else "")]
                      for label in ("bench", "plain", "wrapped")}
            sizes = {label: len(rows) for label, rows in donors.items()}
            n = min(sizes.values())
            probs = None
            if n >= 5:
                selection = {label: nsmallest(n, rows) if audit else sorted(rows)[:n] for label, rows in donors.items()}
                counts = {label: Counter(u for _, u in rows) for label, rows in selection.items()}
                probs = prior.probabilities(background[key], counts, n, audit)
            tables[fold, key, g] = sizes, n, probs
    return tables


def analyze(frame, view, old, audit, seed):
    records, plain = prior.prepare(frame, view, audit)
    assert records == [{k: v for k, v in r.items() if k != "scores"} for r in old["records"]]
    events = add_shape(plain)
    frozen = {(r["source_index"], w, i, side): (g, neighbor, gains)
              for r in old["records"] for w, i, side, g, neighbor, _, *gains in r.get("scores", [])}
    groups, covered = defaultdict(list), {-1: [], 1: []}
    targets = Counter()
    tables = fitted(events, audit)
    for row, w, i, key, (form, g), neighbor, _ in events:
        if form != "wrapped":
            continue
        side = key[1]
        targets[side] += 1
        original_g, original_neighbor, original = frozen.pop((row["source_index"], w, i, side))
        assert (g, neighbor) == (original_g, original_neighbor)
        _, n, probs = tables[row["fold"], key, g]
        item = [w, i, side, g, neighbor, key[2], n]
        row.setdefault("targets", []).append(item)
        if probs is None:
            continue
        covered[side].append(row["group"])
        j = prior.UNITS.index(neighbor)
        ratio = prior.prior.inputs.log_ratio
        unadjusted = -original[3]
        gap = ratio(probs["wrapped"][j], probs["composition"][j], audit)
        over_base = ratio(probs["wrapped"][j], probs["background"][j], audit)
        gains = [unadjusted, gap, over_base, unadjusted-gap]
        item.extend(gains)
        groups[row["group"]].append(gains)
    assert not frozen
    support = {str(s): dict(targets=targets[s], covered=len(v), covered_groups=len(set(v))) for s, v in covered.items()}
    passes = all(v["covered"] >= 75 and v["covered_groups"] >= 15 for v in support.values())
    data = dict(records=records, support=support, passes=passes,
                donor_sizes=[[fold, *key, g, n, sizes] for (fold, key, g), (sizes, n, _) in tables.items()])
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {metric: sampler([
        dict(group=g, glyphs=len(rows), gain_bits=prior.prior.common.group_total([r[i] for r in rows]))
        for g, rows in sorted(groups.items())], seed)["summary"] for i, metric in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    old = read(f"results/E1434/{phase}.json.gz")
    assert old["outcome"] == "WRAPPED_ADVANTAGE"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.inputs.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, view, old["views"][view], audit, 1435000+i)

    def wins(metric):
        return all(d["summaries"][metric]["mean"] > .01 and d["summaries"][metric]["low"] > 0 for d in views.values())

    if not all(d["passes"] for d in views.values()):
        outcome = "UNASSESSABLE_SUPPORT"
    elif all(wins(m) for m in ("original_gap", "matched_gap", "matched_background")):
        outcome = "PERSISTENT"
    elif wins("original_gap") and wins("gap_reduction") and all(
        d["summaries"]["matched_gap"]["low"] >= -.03 and d["summaries"]["matched_gap"]["high"] <= .03
        for d in views.values()
    ):
        outcome = "ATTENUATED"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    prior.selfcheck(audit)
    words = ["ockhy", "ochy", "oky", "ockhy", "achyo", "choy"]
    frame = [dict(source_index=i, locus=str(i), page=str(i), group=str(i), fold=int(i != 0), line=w)
             for i, w in enumerate(words)]
    _, events = prior.prepare(frame, "owned", audit)
    shaped = add_shape(events)
    tables = fitted(shaped, audit)
    for side in (-1, 1):
        key = ("first", side, 3, 1)
        assert tables[0, key, "k"] == (dict(bench=1, plain=1, wrapped=1), 1, None)
        assert tables[1, key, "k"] == (dict(bench=0, plain=0, wrapped=1), 0, None)
    assert any(key == ("first", 1, 3, 0) for _, _, _, key, _, _, _ in shaped)


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: exact length, offset, donor and held-fold checks passed")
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
            base.near(result, base.readgz(p), "exact word shape comparison")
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
