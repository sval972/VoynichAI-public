"""Measure wrapped-context transfer after removing recurring masked frames."""
from collections import Counter, defaultdict
from heapq import nsmallest
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1435 as matched

prior, base, archive = matched.prior, matched.base, matched.archive
OUT = "results/E1436"
REG = "data/metadata/E1436_registration.json"
CAP = matched.CAP
LABELS = ("bench", "plain", "wrapped")
METRICS = ("unrestricted_gap", "excluded_gap", "excluded_background", "gap_reduction")


def sources():
    seal = base.load("data/metadata/E1435_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {phase: prior.prior.inputs.sources() | seal[phase]["outputs"] for phase in ("producer", "auditor")}


def mask(units, i, side, audit):
    j = i+side
    if audit:
        start = min(i, j)
        return tuple(units[:start] + units[start+2:])
    return tuple(u for index, u in enumerate(units) if index not in (i, j))


def word_frames(events, audit):
    words = defaultdict(dict)
    for row, w, i, (_, side, _, _), _, neighbor, _ in events:
        word = words[row["source_index"], w]
        j = i+side
        assert j not in word or word[j] == neighbor
        word[j] = neighbor
    ordered = {k: [word[i] for i in range(len(word))] for k, word in words.items()}
    output = []
    for row, w, i, key, label, neighbor, rank in events:
        units = ordered[row["source_index"], w]
        assert len(units) == key[2]
        output.append((row, w, i, key, label, neighbor, rank, mask(units, i, key[1], audit)))
    return output


def fitting(events):
    tables = {}
    for fold in range(5):
        background, pools = defaultdict(Counter), defaultdict(list)
        for row, _, _, key, label, neighbor, rank, frame in events:
            if row["fold"] != fold:
                background[key][neighbor] += 1
                if label[0] != "other":
                    pools[key, label].append((rank, neighbor, frame))
        tables[fold] = background, pools
    return tables


def compare(donors, frame, background, audit):
    filtered = {label: [d for d in rows if d[2] != frame] for label, rows in donors.items()}
    sizes = [len(filtered[label]) for label in LABELS]
    n = min(sizes)
    if n < 5:
        return sizes, None, None
    selects = [{label: nsmallest(n, rows) if audit else sorted(rows)[:n] for label, rows in pool.items()}
               for pool in (donors, filtered)]
    affected = [sum(f == frame for _, _, f in selects[0][label]) for label in LABELS]
    forecasts = [prior.probabilities(background, {label: Counter(u for _, u, _ in rows)
                                                for label, rows in sample.items()}, n, audit)
                 for sample in selects]
    return sizes, affected, forecasts


def analyze(frame, view, old, audit, seed):
    records, events = prior.prepare(frame, view, audit)
    assert records == [{k: v for k, v in r.items() if k != "targets"} for r in old["records"]]
    events = word_frames(matched.add_shape(events), audit)
    frozen = {(r["source_index"], w, i, side): (g, neighbor, length, n)
              for r in old["records"] for w, i, side, g, neighbor, length, n, *_ in r.get("targets", [])}
    donor_sizes = {(fold, (role, side, length, i), g): sizes
                   for fold, role, side, length, i, g, _, sizes in old["donor_sizes"]}
    fitted = fitting(events)
    groups, targets = defaultdict(list), Counter()
    covered, changed = {-1: [], 1: []}, {-1: [], 1: []}
    replacements = {-1: Counter(), 1: Counter()}
    for row, w, i, key, (form, g), neighbor, _, frame in events:
        if form != "wrapped":
            continue
        side = key[1]
        fold = row["fold"]
        targets[side] += 1
        background, pools = fitted[fold]
        donors = {label: pools[key, (label, g if label != "bench" else "")] for label in LABELS}
        sizes = {label: len(rows) for label, rows in donors.items()}
        assert sizes == donor_sizes[fold, key, g]
        assert frozen.pop((row["source_index"], w, i, side)) == (g, neighbor, key[2], min(sizes.values()))
        remaining, affected, predictions = compare(donors, frame, background[key], audit)
        item = [w, i, side, g, key[2], remaining]
        row.setdefault("targets", []).append(item)
        if predictions is None:
            continue
        covered[side].append(row["group"])
        for label, count in zip(LABELS, affected, strict=True):
            replacements[side][label] += count
        if affected[2]:
            changed[side].append(row["group"])
        j = prior.UNITS.index(neighbor)
        ratio = prior.prior.inputs.log_ratio
        unrestricted, excluded = predictions
        gap = ratio(unrestricted["wrapped"][j], unrestricted["composition"][j], audit)
        alternate = ratio(excluded["wrapped"][j], excluded["composition"][j], audit)
        over_base = ratio(excluded["wrapped"][j], excluded["background"][j], audit)
        gains = [gap, alternate, over_base, gap-alternate]
        item.extend([affected, *gains])
        groups[row["group"]].append(gains)
    assert not frozen
    support = {str(s): dict(targets=targets[s], covered=len(v), covered_groups=len(set(v)),
                            changed_wrapped=len(changed[s]), changed_wrapped_groups=len(set(changed[s])),
                            replaced=dict(replacements[s])) for s, v in covered.items()}
    changed_groups = changed[-1]+changed[1]
    side_passes = all(v["covered"] >= 50 and v["covered_groups"] >= 12 for v in support.values())
    passes = side_passes and len(changed_groups) >= 40 and len(set(changed_groups)) >= 10
    data = dict(records=records, support=support, passes=passes,
                changed_wrapped=len(changed_groups), changed_wrapped_groups=len(set(changed_groups)))
    if not side_passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([
        dict(group=g, glyphs=len(rows), gain_bits=prior.prior.common.group_total([r[i] for r in rows]))
        for g, rows in sorted(groups.items())], seed)["summary"] for i, m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    old = read(f"results/E1435/{phase}.json.gz")
    assert old["outcome"] == "PERSISTENT"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.inputs.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, view, old["views"][view], audit, 1436000+i)

    def wins(metric):
        return all(d["summaries"][metric]["mean"] > .01 and d["summaries"][metric]["low"] > 0 for d in views.values())

    if not all(d["passes"] for d in views.values()):
        outcome = "UNASSESSABLE_SUPPORT"
    elif all(wins(m) for m in ("unrestricted_gap", "excluded_gap", "excluded_background")):
        outcome = "SURVIVES"
    elif wins("unrestricted_gap") and wins("gap_reduction") and all(
        d["summaries"]["excluded_gap"]["low"] >= -.03 and d["summaries"]["excluded_gap"]["high"] <= .03
        for d in views.values()
    ):
        outcome = "REDUCED_TO_SMALL"
    else:
        outcome = "UNRESOLVED"
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    matched.selfcheck(audit)
    for i, side in ((1, -1), (0, 1)):
        assert mask(["a", "ch", "y", "r"], i, side, audit) == ("y", "r")
        assert mask(["o", "G", "y", "r"], i, side, audit) == ("y", "r")
        assert mask(["o", "G", "d", "r"], i, side, audit) != ("y", "r")
    donors = {label: [(0, "o", ("y",))]+[(i, "a", ("r",)) for i in range(1, n+1)]
              for label, n in zip(LABELS, (5, 7, 6), strict=True)}
    sizes, affected, (unrestricted, excluded) = compare(donors, ("y",), Counter(a=1, o=1), audit)
    assert sizes == [5, 7, 6] and affected == [1, 1, 1]
    assert unrestricted["background"] == excluded["background"]
    assert excluded["wrapped"][prior.UNITS.index("a")] > unrestricted["wrapped"][prior.UNITS.index("a")]


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: masked-frame invariance and donor replacement checks passed")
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
            base.near(result, base.readgz(p), "masked frame exclusion")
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
