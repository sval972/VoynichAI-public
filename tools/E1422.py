"""Compare decay and exchangeability with the same adjacent q-count law."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import json
from math import fsum, log2, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1421 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1422"
REG = "data/metadata/E1422_registration.json"
CAP = prior.CAP
METRICS = ("decay_exchangeable", "decay_reset", "exchangeable_reset")


def exchangeable(rows, audit):
    if audit:
        plus = prod(a for a, _ in reversed(rows))
        minus = prod(b for _, b in reversed(rows))
        iid = prod((a+b)/2 for a, b in reversed(rows))
        return fsum((plus/4, minus/4, iid/2))
    return (prior.mass(rows, 4, False)+prior.mass(rows, 2, False))/2


def prepare(old):
    records = {r["source_index"]: r for r in old["records"]}
    assert len(records) == len(old["records"]) == old["support"]["lines"]
    factors = {i: prior.normalize(r["count_factors"]) for i, r in records.items()}
    visited, runs = set(), {}
    links, informative = Counter(), Counter()
    for group, paths in sorted(old["runs"].items()):
        runs[group] = []
        for path in paths:
            ids = path["lines"]
            for i in ids:
                assert i not in visited and records[i]["group"] == group
                visited.add(i)
            assert len({records[i]["page"] for i in ids}) == 1
            active = [j for j, i in enumerate(ids) if records[i]["informative"]]
            variable = len(active) >= 2 and active[-1]-active[0] >= 2
            links[group] += len(ids)-1
            if variable:
                informative[group] += len(ids)-1
            runs[group].append(dict(lines=ids, variable=variable, frozen=path.get("gains")))
    assert visited == records.keys() and links.total() == old["support"]["links"]
    support = dict(lines=len(records), links=links.total(), informative_links=informative.total(),
                   informative_groups=len(informative),
                   passes=informative.total() >= 60 and len(informative) >= 12)
    return dict(support=support, records=list(records.values()), runs=runs), factors, links


def score(data, factors, links, audit, seed):
    groups = defaultdict(list)
    for group, runs in data["runs"].items():
        for run in runs:
            if len(run["lines"]) < 2:
                assert run["frozen"] is None
                continue
            rows = [factors[i] for i in run["lines"]]
            d = prior.mass(rows, 3, audit)
            r = prior.mass(rows, 2, audit)
            e = exchangeable(rows, audit)
            gains = [log2(d/e), log2(d/r), log2(e/r)]
            assert abs(gains[1]-run["frozen"][0]) < 1e-10
            assert abs(gains[0]-gains[1]+gains[2]) < 1e-11
            if len(rows) == 2:
                assert abs(gains[0]) < 1e-12
            run["gains"] = gains
            groups[group].append(gains)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, metric in enumerate(METRICS):
        ledger = []
        for g, values in sorted(groups.items()):
            n = links[g]
            gain = fsum(r[i] for r in values)
            ledger.append(dict(group=g, glyphs=n, gain_bits=0. if abs(gain) <= n*1e-12 else gain))
        summaries[metric] = sampler(ledger, seed)["summary"]
    return data | dict(summaries=summaries)


def decision(stats):
    if all(s[m]["mean"] > .005 and s[m]["low"] > 0 for s in stats for m in ("decay_exchangeable","decay_reset")):
        return "DECAY_GAIN"
    if all(s["exchangeable_reset"]["mean"] > .005 and s["exchangeable_reset"]["low"] > 0
           and s["decay_exchangeable"]["mean"] < -.005 and s["decay_exchangeable"]["high"] < 0
           for s in stats):
        return "EXCHANGEABLE_GAIN"
    if all(s["decay_exchangeable"]["low"] >= -.005 and s["decay_exchangeable"]["high"] <= .005 for s in stats):
        return "SMALL_GAP"
    return "UNRESOLVED"


def evaluate(read, phase, audit):
    old = read(f"results/E1420/{phase}.json.gz")
    assert old["outcome"] == "PERSIST_GAIN"
    prepared = {v: prepare(old["views"][v]) for v in base.VIEWS}
    if not all(p[0]["support"]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: p[0] for v, p in prepared.items()})
    views = {v: score(*p, audit, 1422000+i) for i, (v, p) in enumerate(prepared.items())}
    for v, result in views.items():
        frozen = old["views"][v]["summaries"]["persist_reset"]["mean"]
        assert abs(result["summaries"]["decay_reset"]["mean"]-frozen) < 1e-10
    return dict(outcome=decision([v["summaries"] for v in views.values()]), views=views)


def selfcheck(audit):
    for a, b in product((0, 1), repeat=2):
        decay = Fraction(3 if a == b else 1, 8)
        mixture = Fraction(1, 2)*Fraction(int(a == b), 2)+Fraction(1, 2)*Fraction(1, 4)
        assert decay == mixture
    rows = [(1/3, 2/3), (.2,.8), (.4,.6)]
    assert abs(prior.mass(rows[:2],3,audit)-exchangeable(rows[:2],audit)) < 1e-12
    assert abs(prior.mass(rows,3,audit)-exchangeable(rows,audit)) > 1e-4
    for calc in (lambda a: prior.mass(a,3,audit), lambda a: exchangeable(a,audit)):
        masses = [calc([r[::-1] if q else r for r,q in zip(rows, f, strict=True)])
                  for f in product((0,1), repeat=3)]
        assert abs(fsum(masses)-1) < 1e-12


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == prior.sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: matched adjacent law, longer-run difference and mass verified")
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

            result = evaluate(read, phase, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "matched neighbor q dependence")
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
