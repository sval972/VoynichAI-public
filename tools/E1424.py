"""Verify cross-run scores using only the sealed E1423 producer output."""
from collections import defaultdict
from decimal import Decimal, localcontext
import gzip
from hashlib import sha256
from io import BytesIO
from itertools import product
import json
from math import fsum, prod
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"results/E1424"
REG = ROOT/"data/metadata/E1424_registration.json"
CLOSURE = ROOT/"data/metadata/E1423_exposure_and_closure.json"
SOURCE = "results/E1423/producer.json.gz"
CAP = 4*1024**2
VIEWS = ("ZL_EVA", "IT_EVA")
ONE = Decimal(1)
TOLERANCE = Decimal("1e-10")
NEAR_ZERO = Decimal("1e-12")


def load(path):
    return json.loads(path.read_text(encoding="utf8"), parse_float=Decimal)


def write(path, value):
    with path.open("x", encoding="utf8", newline="\n") as output:
        json.dump(value, output, indent=2, sort_keys=True)
        output.write("\n")


def close_number(a, b):
    assert abs(Decimal(a)-Decimal(b)) <= TOLERANCE, (a,b)


def conditional(run):
    # Divide each line by its sign average, then apply the two run mixtures.
    normalized = [[2*x/sum(pair) for x in pair] for pair in run]
    return [(ONE+prod(pair[j] for pair in normalized))/2 for j in (0,1)]


def ratio(pairs):
    shared = sum(prod(p[j] for p in pairs) for j in (0,1))/2
    independent = prod(sum(p)/2 for p in pairs)
    return shared/independent


def inspect(data):
    lines = {r["source_index"]: r for r in data["records"]}
    assert len(lines) == len(data["records"])
    totals = defaultdict(list)
    seen, sides, active_groups = set(), set(), set()
    links = active_sides = linked_sides = 0
    side_gains = []
    for side in data["sides"]:
        group, page = side["group"], side["page"]
        assert (group,page) not in sides and side["runs"]
        sides.add((group,page))
        side_links, active_runs, pairs = 0, 0, []
        for run in side["runs"]:
            ids = run["lines"]
            assert ids
            factors = []
            for i in ids:
                r = lines[i]
                assert i not in seen and (r["group"], r["page"]) == (group,page)
                seen.add(i)
                assert len(r["count_factors"]) == 2 and min(r["count_factors"]) > 0
                factors.append(r["count_factors"])
            side_links += len(ids)-1
            a, b = conditional(factors)
            is_active = abs(a-b) > max(a,b)*NEAR_ZERO
            assert is_active == run["informative"]
            active_runs += is_active
            pair = [2*a/(a+b), 2*b/(a+b)]
            assert isinstance(run["pair"], list)
            for actual, expected in zip(pair, run["pair"], strict=True):
                close_number(actual, expected)
            pairs.append([a,b])
        assert side["links"] == side_links
        links += side_links
        active = side_links > 0 and active_runs >= 2
        assert active == side["informative"]
        if active:
            active_sides += 1
            active_groups.add(group)
        if not side_links:
            assert "gain" not in side
            continue
        linked_sides += 1
        gain = ratio(pairs).ln()/Decimal(2).ln()
        close_number(gain, side["gain"])
        n = len(pairs)-1
        side_gains.append(dict(group=group, page=page, additional_runs=n, gain=float(gain)))
        if n:
            totals[group].append((n,gain))
        else:
            close_number(gain, 0)
    assert seen == lines.keys()
    groups = {}
    for g, entries in sorted(totals.items()):
        n = sum(n for n, _ in entries)
        gain = sum(gain for _, gain in entries)
        groups[g] = (n, 0. if abs(gain) <= n*NEAR_ZERO else float(gain))
    support = dict(lines=len(lines), verified_links=links, sides=len(sides), linked_sides=linked_sides,
                   informative_sides=active_sides, informative_groups=len(active_groups),
                   additional_runs=sum(n for n, _ in groups.values()),
                   passes=active_sides >= 25 and len(active_groups) >= 15)
    assert support == data["support"]
    return support, groups, side_gains


def resample(groups, seed):
    entries = list(groups.values())
    values = [gain/n for n, gain in entries]
    indices = np.random.Generator(np.random.PCG64(seed)).integers(0,len(values),(2000,len(values))).tolist()
    draws = sorted(fsum(values[i] for i in ix)/len(ix) for ix in indices)
    lower, upper = .025*(len(draws)-1), .975*(len(draws)-1)

    def interpolate(x):
        i = int(x)
        return draws[i]+(x-i)*(draws[i+1]-draws[i])

    return dict(mean=fsum(values)/len(values), low=interpolate(lower), high=interpolate(upper),
                negative_groups=sum(x < 0 for x in values),
                pooled=fsum(g for _, g in entries)/sum(n for n, _ in entries))


def decision(summaries):
    if all(s["mean"] > .01 and s["low"] > 0 for s in summaries):
        return "SIDE_GAIN"
    if all(s["mean"] < -.01 and s["high"] < 0 for s in summaries):
        return "RUN_GAIN"
    if all(s["low"] >= -.01 and s["high"] <= .01 for s in summaries):
        return "SMALL_GAP"
    return "UNRESOLVED"


def verify(saved):
    views = {}
    with localcontext() as ctx:
        ctx.prec = 60
        for i, v in enumerate(VIEWS):
            view = saved["views"][v]
            support, groups, sides = inspect(view)
            assert support["passes"]
            summary = resample(groups, 1423000+i)
            assert summary["negative_groups"] == view["summary"]["negative_groups"]
            for k in ("mean", "low", "high", "pooled"):
                close_number(summary[k], view["summary"][k])
            views[v] = dict(support=support, summary=summary, groups=groups, side_scores=sides)
    outcome = decision([d["summary"] for d in views.values()])
    assert outcome == saved["outcome"] == "SIDE_GAIN"
    return dict(status="SAVED_ARITHMETIC_PASS", original_producer_outcome=outcome, views=views)


def selfcheck():
    with localcontext() as ctx:
        ctx.prec = 60
        cases = [[Decimal("0.4"), Decimal("0.6")], [Decimal("0.1"), Decimal("0.9")]]
        assert ratio([conditional(cases)]) == 1
        mixture = [ratio([conditional([p[::-1] if q else p]) for p,q in zip(cases,flags,strict=True)])
                   for flags in product((0,1),repeat=2)]
        assert sum(mixture) == 4 and mixture[0] > 1
        factors = [[Decimal("0.5"), Decimal("0.5")]]*3
        owned = dict(records=[dict(source_index=i,group="g",page="p",count_factors=p) for i,p in enumerate(factors)],
                     sides=[dict(group="g",page="p",links=1,informative=False,gain=Decimal("1e-16"),
                                 runs=[dict(lines=[0,1],pair=[1,1],informative=False),
                                       dict(lines=[2],pair=[1,1],informative=False)])],
                     support=dict(lines=3,verified_links=1,sides=1,linked_sides=1,informative_sides=0,
                                  informative_groups=0,additional_runs=1,passes=False))
        assert inspect(owned)[1] == {"g": (1,0.)}
        owned["sides"][0]["runs"][1]["lines"] = [1]
        try:
            inspect(owned)
        except AssertionError:
            pass
        else:
            raise AssertionError("duplicate line accepted")


def main(preflight):
    selfcheck()
    closure = load(CLOSURE)
    reg = load(REG)
    assert closure["closed"] and closure["outcome"] == "AUDIT_FAILED_CONTAINER"
    assert reg["source"] == closure["producer"]["outputs"] and list(reg["source"]) == [SOURCE]
    for path, digest in reg["bindings"].items():
        assert sha256((ROOT/path).read_bytes()).hexdigest() == digest
    if preflight:
        print("Saved output check: decimal likelihoods, JSON lists, zero and duplicate geometry verified")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    write(OUT/"started.json", dict(source=reg["source"], passes=1))
    try:
        with (ROOT/SOURCE).open("rb") as source:
            blob = source.read(CAP+1)
        assert len(blob) <= CAP and sha256(blob).hexdigest() == reg["source"][SOURCE]
        with gzip.GzipFile(fileobj=BytesIO(blob)) as zipped:
            decoded = zipped.read(CAP+1)
        assert len(decoded) <= CAP
        result = verify(json.loads(decoded, parse_float=Decimal))
        assert time.monotonic()-start < 90
        output = OUT/"result.json"
        write(output, result)
        write(OUT/"complete.json", dict(status=result["status"], original_producer_outcome=result["original_producer_outcome"],
              source=reg["source"], output_sha256=sha256(output.read_bytes()).hexdigest(), remaining_passes=0))
        print(result["status"])
    except BaseException as error:
        write(OUT/"original_failure.json", dict(error_type=type(error).__name__, error=str(error), remaining_passes=0))
        raise


if __name__ == "__main__":
    main("--preflight" in sys.argv)
