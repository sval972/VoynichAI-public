"""Compute the optimal first-zero coverage of a fixed tablet budget."""
from bisect import bisect_left
from collections import Counter, defaultdict
import gzip
from itertools import accumulate, product
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1453 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1454"
REG = "data/metadata/E1454_registration.json"
CAP = prior.CAP
SEAL = "data/metadata/E1453_exposure_and_closure.json"
BUDGET = 60


def sources():
    seal = base.load(SEAL)
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {phase: seal[phase]["outputs"] for phase in ("producer", "auditor")}


def best_one(demands, cap, audit):
    if audit:
        coverage = sum(n for (_, stop), n in demands.items() if stop)
        best = coverage
        for age in range(1, cap):
            coverage += demands[age, False]-demands[age, True]
            best = max(best, coverage)
        assert coverage == sum(n for (_, stop), n in demands.items() if not stop)
        return best
    return max(sum(n for (age, stop), n in demands.items() if (age >= t) == stop) for t in range(1, cap+1))


def greedy_curve(cells):
    increments = []
    for i, (one, full) in enumerate(cells):
        assert 0 < one <= full <= 2*one
        increments.append((one, i, 1))
        if one < full:
            increments.append((full-one, i, 2))
    increments.sort(key=lambda x: (-x[0], x[1], x[2]))
    return list(accumulate([0]+[value for value, _, _ in increments]))


def dynamic_curve(cells):
    curve = [0]
    for one, full in cells:
        options = [0, one] if one == full else [0, one, full]
        curve = [max(curve[b-cost]+val for cost, val in enumerate(options) if 0 <= b-cost < len(curve))
                 for b in range(len(curve)+len(options)-1)]
    return curve


def analyze(view, expected, audit):
    assert view["support"] == expected["support"] and view["totals"] == expected["totals"]
    zeros, certificates = view["records"]["zeros"], view["records"]["certificates"]
    cap = view["support"]["finite_search_cap"]
    demands, seen, groups = defaultdict(Counter), set(), set()
    for source_index, index, group, kind, a, b, glyph, age, stop in zeros:
        assert (source_index, index) not in seen and kind in prior.GAPS
        assert type(age) is int and 1 <= age < cap and type(stop) is bool
        seen.add((source_index, index))
        groups.add(group)
        demands[a, b, glyph][age, stop] += 1
    assert len(zeros) == view["support"]["first_zeros"] and len(groups) == view["support"]["groups"]
    assert len(certificates) == len(demands) == view["support"]["cells"]
    choices, records = [], []
    for r in certificates:
        cell = tuple(r["address_glyph"])
        counts = demands.pop(cell)
        assert [[a, stop, n] for (a, stop), n in sorted(counts.items())] == r["requests"]
        full = counts.total()
        one = best_one(counts, cap, audit)
        assert len(r["unrestricted"]) == (1 if one == full else 2)
        choices.append((one, full))
        records.append([*cell, one, full])
    assert not demands
    curve = (dynamic_curve if audit else greedy_curve)(choices)
    assert curve[-1] == len(zeros) and len(curve)-1 == view["totals"]["unrestricted_minimum"]
    assert all(a < b for a, b in zip(curve, curve[1:]))
    covered = curve[min(BUDGET, len(curve)-1)]
    support = dict(demands=len(zeros), groups=len(groups), cells=len(choices), passes=len(zeros) >= 500 and len(groups) >= 20)
    assert support["passes"] == view["passes"]
    summary = dict(maximum_at_60=covered, fraction_at_60=covered/len(zeros) if zeros else None,
                   minimum_for_50=bisect_left(curve, (len(zeros)+1)//2),
                   minimum_for_90=bisect_left(curve, (9*len(zeros)+9)//10),
                   minimum_for_100=len(curve)-1)
    return dict(records=dict(cell_options=records, frontier=curve), support=support, summary=summary)


def evaluate(read, phase, audit):
    old = read(f"results/E1453/{phase}.json.gz")
    receipt = base.load(SEAL)[phase]
    assert old["outcome"] == receipt["outcome"] == ["SUBSTANTIAL_ADDITIONS", "CEILING8_INFEASIBLE"]
    views = {v: analyze(old["views"][v], receipt["views"][v], audit) for v in base.VIEWS}
    if not all(d["support"]["passes"] for d in views.values()):
        outcome = "UNASSESSABLE_SUPPORT"
    else:
        meets = [10*d["summary"]["maximum_at_60"] >= 9*d["support"]["demands"] for d in views.values()]
        outcome = "SMALL_PATCH_CAN_COVER" if all(meets) else "MIXED" if any(meets) else "SMALL_PATCH_INSUFFICIENT"
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    demands = Counter({(2, False): 5, (1, True): 4, (3, True): 3})
    assert best_one(demands, 4, audit) == 8
    demands = Counter({(2, False): 5, (2, True): 5})
    assert best_one(demands, 3, audit) == 5
    for cells in ([(5, 10), (5, 9), (7, 7)], [(2, 2)], [(3, 5), (6, 8), (2, 4), (4, 4)]):
        options = [[0, a, b] if a < b else [0, a] for a, b in cells]
        allocations = list(product(*(range(len(o)) for o in options)))
        exact = [max(sum(options[i][c] for i, c in enumerate(allocation)) for allocation in allocations
                     if sum(allocation) <= budget) for budget in range(sum(len(o)-1 for o in options)+1)]
        assert (dynamic_curve if audit else greedy_curve)(cells) == exact


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: exact budget frontier, cell maximum and tie checks passed")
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
            base.near(result, base.readgz(p), "published shelf limited patch coverage")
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
