"""Attribute saved y-cue score gaps to locus coverage and weights."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1416 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1446"
REG = "data/metadata/E1446_registration.json"
CAP = prior.CAP
SEAL = "data/metadata/E1445_exposure_and_closure.json"


def sources():
    seal = base.load(SEAL)
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {phase: seal[phase]["outputs"] for phase in ("producer", "auditor")}


def mean(values, audit):
    return (sum(map(Fraction, values)) if audit else fsum(values))/len(values)


def index(view, audit):
    loci, groups, seen = {}, defaultdict(list), set()
    for row in view["records"]:
        locus = row["locus"]
        assert locus not in seen
        seen.add(locus)
        items = row.get("complement", [])
        assert len({t[0] for t in items}) == len(items)
        for item in items:
            assert len(item) in (7, 8) and (len(item) == 8) == (min(item[6]) >= 5)
        supported = [(item[0], item[-1]) for item in items if len(item) == 8]
        if not supported:
            continue
        group = row["group"]
        gains = [gain for _, gain in supported]
        loci[locus] = (group, row["page"], row["fold"], row["reason"], row["source_index"], supported, gains)
        groups[group].extend(gains)
    all_gains = [v for values in groups.values() for v in values]
    assert len(all_gains) == view["support"]["covered"] and len(groups) == view["support"]["covered_groups"]
    original = dict(mean=float(mean([mean(v, audit) for v in groups.values()], audit)),
                    pooled=float(mean(all_gains, audit)), targets=len(all_gains), groups=len(groups))
    base.near(original["mean"], view["summary"]["mean"], "E1445 original equal-group mean")
    base.near(original["pooled"], view["summary"]["pooled"], "E1445 original pooled mean")
    return loci, groups, original


def common(left, right):
    groups, ledger = defaultdict(list), []
    for locus in sorted(left.keys() & right.keys()):
        z, i = left[locus], right[locus]
        assert z[:4] == i[:4] and z[3] in ("COUNT_DISAGREEMENT", "LOCAL_MISMATCH")
        group, page, fold, why = z[:4]
        groups[group].append((z[-1], i[-1]))
        ledger.append([locus, group, page, fold, why, z[4], i[4], [j for j, _ in z[5]], [j for j, _ in i[5]]])
    return groups, ledger


def stage(groups, zgroups, igroups, audit):
    output = {}
    for group, pairs in sorted(groups.items()):
        za, ia = mean(zgroups[group], audit), mean(igroups[group], audit)
        zloc, iloc = zip(*pairs, strict=True)
        zb, ib = (mean([v for scores in a for v in scores], audit) for a in (zloc, iloc))
        zc, ic = (mean([mean(scores, audit) for scores in a], audit) for a in (zloc, iloc))
        a, b, c = ia-za, ib-zb, ic-zc
        output[group] = dict(group_gap=a, locus_gap=b, equal_gap=c, locus_coverage=a-b,
                             locus_weight=b-c, joint_reduction=a-c, zl_equal=zc, it_equal=ic)
        assert abs(float((a-b)+(b-c)+c-a)) < 1e-12
    return output


def evaluate(read, phase, audit):
    old = read(f"results/E1445/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    z, i = (index(old["views"][view], audit) for view in base.VIEWS)
    groups, ledger = common(z[0], i[0])
    coverage = dict(loci=len(ledger), groups=len(groups), zl_targets=sum(len(r[7]) for r in ledger),
                    it_targets=sum(len(r[8]) for r in ledger), reasons=dict(Counter(r[4] for r in ledger)))
    originals = dict(zip(base.VIEWS, (z[2], i[2]), strict=True))
    view = dict(support=coverage, originals=originals, records=ledger)
    if coverage["loci"] < 75 or coverage["groups"] < 15 or min(coverage["zl_targets"], coverage["it_targets"]) < 150:
        return dict(outcome="UNASSESSABLE_SUPPORT", views={"matched": view})
    values = stage(groups, z[1], i[1], audit)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([
        dict(group=g, glyphs=1, gain_bits=prior.group_total([float(row[m])]))
        for g, row in values.items()], 1446000)["summary"] for m in next(iter(values.values()))}
    e, r = summaries["equal_gap"], summaries["joint_reduction"]
    small = e["low"] >= -.02 and e["high"] <= .02
    if small and r["mean"] > .01 and r["low"] > 0:
        outcome = "COVERAGE_ATTENUATION"
    elif e["mean"] > .02 and e["low"] > 0:
        outcome = "IT_RESIDUAL"
    elif e["mean"] < -.02 and e["high"] < 0:
        outcome = "ZL_RESIDUAL"
    elif small:
        outcome = "SMALL_MATCHED_GAP"
    else:
        outcome = "UNRESOLVED"
    view.update(summaries=summaries, full_minus_group=i[2]["mean"]-z[2]["mean"]-summaries["group_gap"]["mean"],
                group_stages={g: {k: float(v) for k, v in row.items()} for g, row in values.items()})
    return dict(outcome=outcome, views={"matched": view})


def selfcheck(audit):
    z = {"l1": ("g", "p", 0, "LOCAL_MISMATCH", 1, [(1, 0.), (2, 0.)], [0., 0.]),
         "l2": ("g", "p", 0, "COUNT_DISAGREEMENT", 2, [(1, 2.)], [2.])}
    i = {"l1": ("g", "p", 0, "LOCAL_MISMATCH", 8, [(6, 2.)], [2.]),
         "l2": ("g", "p", 0, "COUNT_DISAGREEMENT", 9, [(1, -2.)], [-2.]),
         "l3": ("g", "p", 0, "MISSING", 10, [(1, 3.)], [3.])}
    groups, ledger = common(z, i)
    assert len(ledger) == 2 and ledger[0][-2:] == [[1, 2], [6]]
    results = stage(groups, {"g": [0., 0., 2.]}, {"g": [2., -2., 3.]}, audit)["g"]
    assert abs(float(results["group_gap"])-1/3) < 1e-12
    assert abs(float(results["locus_gap"])+2/3) < 1e-12
    assert results["equal_gap"] == -1 and abs(float(results["locus_coverage"])-1) < 1e-12
    assert abs(float(results["joint_reduction"])-4/3) < 1e-12


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: common locus weights and telescoping gap checks passed")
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
            base.near(result, base.readgz(p), "common locus coverage attribution")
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
