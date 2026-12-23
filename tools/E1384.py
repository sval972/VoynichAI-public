"""Measure one-substitution excess at and within verified line breaks."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1383 as previous

base, prior, VIEWS = previous.base, previous.prior, previous.VIEWS
OUT = "results/E1384"
REG = "data/metadata/E1384_registration.json"
GEOMETRY = "data/metadata/E1361_exposure_and_closure.json"
REGIMES = ("within", "cross")


def sources(phase):
    geometry = base.load(GEOMETRY)
    assert geometry["closed"] and geometry["auditor"]["status"] == "AUDIT_PASS"
    return prior.prior.sources() | geometry[phase]["outputs"]


def offsets(left, right, cross, audit):
    if audit:
        for i, j in product(range(len(left)), range(len(right))):
            if cross:
                a, b = len(left)-1-i, j+2
                distance = a+b
            else:
                a, b = len(left)-1-i, len(right)-1-j
                distance = j-i
            if 2 <= distance <= 5 and (cross or b <= 3):
                yield distance, a, b, left[i], right[j]
        return
    for distance in range(2, 6):
        if cross:
            for b in range(2, min(distance, len(right)+1)+1):
                a = distance-b
                if a < len(left):
                    yield distance, a, b, left[-1-a], right[b-2]
        else:
            for b in range(min(4, len(left)-distance)):
                a = distance+b
                yield distance, a, b, left[-1-a], right[-1-b]


def cells(edges, rows, audit):
    out = {regime: defaultdict(list) for regime in REGIMES}
    for a, b in edges:
        left, right = rows[a]["words"], rows[b]["words"]
        for regime, other in (("within", left), ("cross", right)):
            for d, i, j, x, y in offsets(left, other, regime == "cross", audit):
                if len(x) == len(y):
                    out[regime][d, i, j, len(x)].append((x, y))
    return out


def counts(pairs, audit):
    observed = sum(prior.related(a, b) for a, b in pairs)
    if audit:
        alternatives = sum(prior.related(a, b) for a, _ in pairs for _, b in pairs)
    else:
        left, right = (Counter(column) for column in zip(*pairs, strict=True))
        index = prior.prior.neighbor_index(left.keys() | right.keys(), False)
        alternatives = sum(n*right[b] for a, n in left.items() for b in index[a])
    return observed, F(alternatives, len(pairs))


def edges_for(view, identities, audit):
    grouped, seen = {}, set()
    for group, runs in view["ledger"].items():
        edges = []
        for row in runs:
            loci = row["loci"]
            for locus, index in zip(loci, row["source_indices"], strict=True):
                r = identities[locus]
                assert locus not in seen and (r["group"], r["source_index"]) == (group, index)
                seen.add(locus)
            if audit:
                edges.extend((loci[i-1], loci[i]) for i in range(1, len(loci)))
            else:
                edges.extend(zip(loci, loci[1:]))
        assert len(edges) == view["links"][group]
        grouped[group] = [list(edge) for edge in edges]
    assert seen == identities.keys() and sum(map(len, grouped.values())) == view["support"]["links"]
    return grouped


def summarize(rows, identities, geometry, audit):
    edges = edges_for(geometry, identities, audit)
    ledgers, estimates = {}, {}
    totals, expectations = Counter(), defaultdict(F)
    for group, links in sorted(edges.items()):
        pools = cells(links, rows, audit)
        ledgers[group] = {r: {} for r in REGIMES}
        by_distance = {r: defaultdict(lambda: [0, 0, F()]) for r in REGIMES}
        for regime, pool in pools.items():
            for key, pairs in sorted(pool.items()):
                n = len(pairs)
                entry = dict(pairs=n)
                if n > 1:
                    obs, exp = counts(pairs, audit)
                    entry.update(observed=obs, expected=str(exp))
                    aggregate = by_distance[regime][key[0]]
                    aggregate[0] += n
                    aggregate[1] += obs
                    aggregate[2] += exp
                ledgers[group][regime]["/".join(map(str, key))] = entry
        distances = sorted(by_distance["within"].keys() & by_distance["cross"].keys())
        if not distances:
            continue
        weight = sum(by_distance["cross"][d][0] for d in distances)
        estimates[group] = {}
        for r in REGIMES:
            contribution = F()
            for d in distances:
                n, obs, exp = by_distance[r][d]
                totals[r] += n
                expectations[r] += exp
                contribution += 1000*(obs-exp)*by_distance["cross"][d][0]/n
            estimates[group][r] = str(contribution/weight)
        estimates[group]["drop"] = str(F(estimates[group]["within"])-F(estimates[group]["cross"]))
    passes = len(estimates) >= 15 and all(totals[r] >= 120 and expectations[r] >= 3 for r in REGIMES)
    support = dict(passes=passes, groups=len(estimates), pairs=dict(totals), links=sum(map(len, edges.values())),
                   expected={r: str(expectations[r]) for r in REGIMES})
    return dict(support=support, ledgers=ledgers, estimates=estimates, edges=edges, identities=identities)


def evaluate(read, phase, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    geometry = read(f"results/E1361/{phase}.json.gz")["views"]
    views = {}
    for v in VIEWS:
        rows, identities = previous.records(read(f"results/E1165/v1/{v}/frame.json.gz"), split, folds, v)
        views[v] = summarize(rows, identities, geometry[v], audit)
    if not all(view["support"]["passes"] for view in views.values()):
        for view in views.values():
            del view["estimates"]
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT", summaries={}, decisions={})
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {v: {r: sampler([dict(group=g, glyphs=1, gain_bits=float(F(s[r])))
                  for g, s in view["estimates"].items()], 1384000+i)["summary"]
                  for r in (*REGIMES, "drop")} for i, (v, view) in enumerate(views.items())}

    def positive(r):
        return all(s[r]["mean"] > 5 and s[r]["low"] > 0 for s in summaries.values())

    decisions = dict(carry=positive("cross"), attenuation=positive("within") and positive("drop"),
                     small_cross=all(s["cross"]["low"] >= -5 and s["cross"]["high"] <= 5 for s in summaries.values()))
    outcome = "DISCRIMINATING_SIGNAL" if any(decisions.values()) else "UNRESOLVED"
    return dict(views=views, outcome=outcome, summaries=summaries, decisions=decisions)


def selfcheck(audit):
    from itertools import permutations

    pairs = [("bat", "cat"), ("bag", "bag"), ("cat", "bat")]
    a, b = zip(*pairs, strict=True)
    obs, exp = counts(pairs, audit)
    assert obs == 2 and exp == F(sum(sum(prior.related(x, y) for x, y in zip(a, order))
                                    for order in permutations(b)), 6)
    words = ["bat", "bag", "cat"]
    assert set(offsets(words, words, True, audit)) == set(offsets(words, words, True, not audit))
    assert set(offsets(words, words, False, audit)) == {(2, 2, 0, "bat", "cat")}
    rows = {k: dict(words=words) for k in "abc"}
    ids = {k: dict(group="g", source_index=i) for i, k in enumerate(rows)}
    fixture = dict(ledger={"g": [dict(loci=["a", "b"], source_indices=[0, 1]),
                                  dict(loci=["c"], source_indices=[2])]}, links={"g": 1}, support={"links": 1})
    result = summarize(rows, ids, fixture, audit)
    assert result["edges"] == {"g": [["a", "b"]]} and result["estimates"] == {}
    assert all(cell == {"pairs": 1} for pool in result["ledgers"]["g"].values() for cell in pool.values())
    base.near(result, json.loads(json.dumps(result)), "serialized fixture")


def main(audit, preflight):
    selfcheck(audit)
    reg = base.load(REG)
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert allowed == sources(phase) and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: distance, no-bridge and labeled permutation fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(p):
                assert p in allowed and p not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=p, digest=allowed[p])) + "\n")
                journal.flush()
                consumed.append(p)
                return json.loads(prior.archive.read_once(p, allowed[p], cap=4*1024**2))

            result = evaluate(read, phase, audit)
        assert set(consumed) == set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "line-break substitution")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < 4*1024**2
        base.write(output, result, True)
        assert time.monotonic()-start < 90
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       support={v: data["support"] for v, data in result["views"].items()},
                       summaries=result["summaries"], decisions=result["decisions"],
                       outputs={output: base.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
