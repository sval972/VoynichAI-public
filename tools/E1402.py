"""Compare literal and grouped length laws on identical TRAIN lines."""
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1401 as model

base, archive = model.base, model.archive
OUT = "results/E1402"
REG = "data/metadata/E1402_registration.json"
CAP = 4 * 1024**2
IDENTITY = ("source_index", "locus", "page", "group", "fold")


def sources():
    seals = [base.load(f"data/metadata/E{n}_exposure_and_closure.json") for n in (1397, 1401)]
    assert all(seal["auditor"]["status"] == "AUDIT_PASS" for seal in seals)
    return {phase: seals[0][phase]["outputs"] | seals[1][phase]["outputs"]
            for phase in ("producer", "auditor")}


def prepare(numeric, old, audit):
    rows = {rep: d["lines"] for rep, d in numeric.items()}
    records = {rep: d["records"] for rep, d in old.items()}
    if audit:
        tables = [sorted(t, key=lambda r: r["source_index"]) for t in
                  (rows["literal"], rows["grouped"], records["literal"], records["grouped"])]
        paired = zip(*tables, strict=True)
    else:
        tables = [{r["source_index"]: r for r in t} for t in
                  (rows["literal"], rows["grouped"], records["literal"], records["grouped"])]
        assert all(len(t) == len(rows["literal"]) and t.keys() == tables[0].keys() for t in tables)
        paired = (tuple(t[i] for t in tables) for i in sorted(tables[0]))
    restricted, grouped, joins, labels = [], [], {}, {}
    for lit, grp, lrecord, grecord in paired:
        identity = {k: lit[k] for k in IDENTITY}
        assert all(all(row[k] == v for k, v in identity.items()) for row in (grp, lrecord, grecord))
        assert lrecord["label"] == grecord["label"]
        i, g = lit["source_index"], lit["group"]
        assert i not in joins
        joins[i] = identity
        assert g not in labels or labels[g] == lrecord["label"]
        labels[g] = lrecord["label"]
        if lrecord["status"] == "ELIGIBLE":
            assert (lrecord["words"], lrecord["glyphs"]) == (len(lit["lengths"]), sum(lit["lengths"]))
        if "unsupported" in grp:
            assert grecord["status"] == "UNSUPPORTED_UNIT"
            assert grecord["unsupported"] == grp["unsupported"]
            lit = identity | dict(unsupported=grp["unsupported"])
        else:
            assert len(lit["lengths"]) == len(grp["lengths"])
            assert grecord["status"] == lrecord["status"]
        restricted.append(lit)
        grouped.append(grp)
    prepared = [model.prepare(dict(lines=r, support=dict(lines=len(joins))), labels, joins)
                for r in (restricted, grouped)]
    assert prepared[0][0]["support"] == prepared[1][0]["support"]
    return prepared


def contrast(literal, grouped, old, audit, seed):
    lrows, grows = literal["group_scores"], grouped["group_scores"]
    assert lrows.keys() == grows.keys()
    for g, row in lrows.items():
        assert row["words"] == grows[g]["words"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    out = {}
    for i, metric in enumerate(model.METRICS):
        paired = [dict(group=g, glyphs=r["words"], gain_bits=grows[g]["totals"][i] - r["totals"][i])
                  for g, r in sorted(lrows.items())]
        unit = sampler(paired, seed)["summary"]
        coverage = literal["summaries"][metric]["mean"] - old["literal"]["summaries"][metric]["mean"]
        original = old["grouped"]["summaries"][metric]["mean"] - old["literal"]["summaries"][metric]["mean"]
        assert abs(unit["mean"] + coverage - original) < 1e-10
        out[metric] = dict(unit=unit, coverage=coverage, original=original)
    return out


def decision(stats):
    if all(s["mean"] > .01 and s["low"] > 0 for s in stats):
        return "GROUPED_INCREASE"
    if all(s["mean"] < -.01 and s["high"] < 0 for s in stats):
        return "GROUPED_DECREASE"
    if all(s["low"] >= -.01 and s["high"] <= .01 for s in stats):
        return "SMALL_UNIT_GAP"
    return "UNRESOLVED"


def evaluate(numeric, old, audit, budget):
    assert numeric["outcome"] == "SMALL_RESIDUAL" and old["outcome"] == "UNRESOLVED"
    prepared = {v: prepare(numeric["views"][v], old["views"][v], audit) for v in base.VIEWS}
    if not all(p[0][0]["support"]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",
                    views={v: dict(support=p[0][0]["support"], records=p[0][0]["records"])
                           for v, p in prepared.items()})
    views = {}
    for i, (v, (lp, gp)) in enumerate(prepared.items()):
        literal = model.score(lp, audit, 1401000+i, budget)
        grouped = model.score(gp, audit, 1401002+i, budget)
        original = old["views"][v]
        old_grouped = original["grouped"]
        ordered = sorted(old_grouped["records"], key=lambda r: r["source_index"])
        base.near(grouped, old_grouped | dict(records=ordered), f"{v} original grouped ledger")
        deltas = contrast(literal, grouped, original, audit, 1402000+i)
        views[v] = dict(literal=literal, grouped=grouped, contrasts=deltas)
    return dict(outcome=decision([v["contrasts"]["own_common"]["unit"] for v in views.values()]),
                views=views)


def selfcheck(audit):
    model.selfcheck(audit)
    row = dict(source_index=1, locus="owned", page="owned", group="owned", fold=0)
    numeric = dict(literal=dict(lines=[row | dict(lengths=[1, 2, 3])]),
                   grouped=dict(lines=[row | dict(unsupported=[1])]))
    old = dict(literal=dict(records=[row | dict(label="A", status="ELIGIBLE", words=3, glyphs=6)]),
               grouped=dict(records=[row | dict(label="A", status="UNSUPPORTED_UNIT", unsupported=[1])]))
    assert all(not p[1] and p[0]["records"][0]["status"] == "UNSUPPORTED_UNIT"
               for p in prepare(numeric, old, audit))
    for value, expected in ((.02, "GROUPED_INCREASE"), (-.02, "GROUPED_DECREASE"),
                            (0, "SMALL_UNIT_GAP")):
        s = dict(mean=value, low=value-.001, high=value+.001)
        assert decision([s, s]) == expected
    assert decision([dict(mean=.02, low=.01, high=.03), dict(mean=-.02, low=-.03, high=-.01)]) == "UNRESOLVED"
    def ledger(offset):
        return dict(group_scores={g: dict(words=10, totals=[10*(x+offset)]*4)
                                  for g, x in (("a", -.01), ("b", .01))},
                    summaries={metric: dict(mean=offset) for metric in model.METRICS})
    delta = contrast(ledger(.02), ledger(.03), dict(literal=ledger(0), grouped=ledger(.03)), audit, 1)
    assert abs(delta["own_common"]["unit"]["mean"] - .01) < 1e-12
    assert abs(delta["own_common"]["coverage"] - .02) < 1e-12


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: normalization, matched restriction, pairing and decisions verified")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []

    def budget():
        assert time.monotonic() - start < 90

    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                budget()
                assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path, digest=allowed[path])) + "\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))

            result = evaluate(read(f"results/E1397/{phase}.json.gz"),
                              read(f"results/E1401/{phase}.json.gz"), audit, budget)
        assert set(consumed) == set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "matched length unit forecasts")
        budget()
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "contrasts") if k in d}
                     for v, d in result["views"].items()}
        for v, d in result["views"].items():
            if "literal" in d:
                summaries[v]["support"] = d["literal"]["support"]
                summaries[v]["matched"] = {rep: d[rep]["summaries"] for rep in ("literal", "grouped")}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       views=summaries, outputs={output: base.sha(output)},
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
