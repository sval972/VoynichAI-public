"""Transfer an off-fold wrapped context adjustment to another gallows letter."""
from collections import Counter, defaultdict
from fractions import Fraction
from heapq import nsmallest
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1436 as exclusion

prior, base, archive = exclusion.prior, exclusion.base, exclusion.archive
OUT = "results/E1437"
REG = "data/metadata/E1437_registration.json"
CAP = exclusion.CAP
GLYPHS = prior.prior.GLYPHS
FORMS = ("plain", "wrapped")
METRICS = ("transfer_plain", "own_transfer", "own_plain")


def sources():
    seal = base.load("data/metadata/E1436_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {phase: prior.prior.inputs.sources() | seal[phase]["outputs"] for phase in ("producer", "auditor")}


def pools_without_frame(pools, key, frame):
    return {g: {form: [d for d in pools[key, (form, g)] if d[2] != frame] for form in FORMS}
            for g in GLYPHS}


def pick(pools, g):
    available = {h: min(len(rows) for letter in (g, h) for rows in pools[letter].values())
                 for h in GLYPHS if h != g}
    donor = max(available, key=available.__getitem__)
    return donor, available[donor]


def normalized_adjustment(plain_g, plain_h, wrapped_h):
    weights = [g*w/h for g, h, w in zip(plain_g, plain_h, wrapped_h, strict=True)]
    total = sum(weights)
    return [w/total for w in weights]


def forecasts(pools, n, g, h, background, audit):
    ratio = Fraction if audit else lambda x, y: x/y
    total = 2*sum(background.values()) + len(prior.UNITS)
    back = [ratio(2*background[u]+1, total) for u in prior.UNITS]
    estimates = {}
    for letter in (g, h):
        for form, pool in pools[letter].items():
            selected = nsmallest(n, pool) if audit else sorted(pool)[:n]
            assert len(selected) == n
            counts = Counter(u for _, u, _ in selected)
            estimates[letter, form] = [(counts[u]+8*b)/(n+8) for u, b in zip(prior.UNITS, back, strict=True)]
    plain = estimates[g, "plain"]
    return plain, normalized_adjustment(plain, estimates[h, "plain"], estimates[h, "wrapped"]), estimates[g, "wrapped"]


def analyze(frame, view, old, audit, seed):
    records, events = prior.prepare(frame, view, audit)
    assert records == [{k: v for k, v in r.items() if k != "targets"} for r in old["records"]]
    events = exclusion.word_frames(exclusion.matched.add_shape(events), audit)
    frozen = {(r["source_index"], w, i, side): (g, length, remaining)
              for r in old["records"] for w, i, side, g, length, remaining, *_ in r.get("targets", [])}
    fitted = exclusion.fitting(events)
    groups, targets, direction = defaultdict(list), Counter(), Counter()
    covered, focal = defaultdict(list), defaultdict(list)
    for row, w, i, key, (form, g), neighbor, _, masked in events:
        if form != "wrapped":
            continue
        side = key[1]
        targets[side] += 1
        background, pools = fitted[row["fold"]]
        usable = pools_without_frame(pools, key, masked)
        original_g, length, remaining = frozen.pop((row["source_index"], w, i, side))
        assert (g, key[2], [len(usable[g][f]) for f in FORMS]) == (original_g, length, remaining[1:])
        h, n = pick(usable, g)
        item = [w, i, side, g, h, key[2], n]
        row.setdefault("targets", []).append(item)
        if n < 5:
            continue
        covered[side].append(row["group"])
        focal[g].append(row["group"])
        direction[g, h] += 1
        plain, transfer, own = forecasts(usable, n, g, h, background[key], audit)
        j = prior.UNITS.index(neighbor)
        ratio = prior.prior.inputs.log_ratio
        gains = [ratio(a[j], b[j], audit) for a, b in ((transfer, plain), (own, transfer), (own, plain))]
        assert abs(gains[0]+gains[1]-gains[2]) < 1e-12
        item.extend(gains)
        groups[row["group"]].append(gains)
    assert not frozen
    support = {str(s): dict(targets=targets[s], covered=len(covered[s]), groups=len(set(covered[s]))) for s in (-1, 1)}
    letters = {g: dict(covered=len(focal[g]), groups=len(set(focal[g]))) for g in GLYPHS}
    passes = (all(v["covered"] >= 50 and v["groups"] >= 12 for v in support.values()) and
              sum(v["covered"] >= 25 and v["groups"] >= 8 for v in letters.values()) >= 2)
    data = dict(records=records, support=support, letters=letters, passes=passes,
                directions={g+h: n for (g, h), n in sorted(direction.items())})
    if not passes:
        return data
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([
        dict(group=g, glyphs=len(rows), gain_bits=prior.prior.common.group_total([r[i] for r in rows]))
        for g, rows in sorted(groups.items())], seed)["summary"] for i, m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def evaluate(read, phase, audit):
    old = read(f"results/E1436/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(prior.prior.inputs.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, view, old["views"][view], audit, 1437000+i)

    def wins(m):
        return all(d["summaries"][m]["mean"] > .01 and d["summaries"][m]["low"] > 0 for d in views.values())

    if not all(d["passes"] for d in views.values()):
        outcome = ["UNASSESSABLE_SUPPORT"]
    else:
        outcome = []
        if wins("transfer_plain"):
            outcome.append("TRANSFER")
        if wins("own_transfer") and wins("own_plain"):
            outcome.append("OWN_PREMIUM")
        outcome = outcome or ["UNRESOLVED"]
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    exclusion.selfcheck(audit)
    key = ("first", -1, 3, 1)
    pool = {}
    for g, n in zip(GLYPHS, (5, 9, 4, 9), strict=True):
        for form in FORMS:
            u = "a" if form == "plain" else "o"
            pool[key, (form, g)] = [(0, "y", ("same",))]+[(i, u, ("other",)) for i in range(1, n+1)]
    usable = pools_without_frame(pool, key, ("same",))
    assert pick(usable, "f") == ("k", 5) and pick(usable, "k") == ("t", 9)
    assert all(d[2] != ("same",) for rows in usable["t"].values() for d in rows)
    plain, transfer, own = forecasts(usable, 5, "f", "k", Counter(), audit)
    assert abs(float(sum(transfer))-1) < 1e-12
    assert max(abs(float(t-o)) for t, o in zip(transfer, own, strict=True)) < 1e-12
    assert transfer[prior.UNITS.index("o")] > plain[prior.UNITS.index("o")]


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: other-identity selection, exclusion and normalization checks passed")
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
            base.near(result, base.readgz(p), "cross-identity context adjustment")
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
