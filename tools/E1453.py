"""Certify minimum additive tablets for saved first-zero shelf events."""
from collections import Counter, defaultdict
import gzip
from itertools import combinations
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1452 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1453"
REG = "data/metadata/E1453_registration.json"
CAP = prior.CAP
SEAL = "data/metadata/E1452_exposure_and_closure.json"
GAPS = {prior.FIRST, *prior.POST}


def sources():
    seal = base.load(SEAL)
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {phase: seal[phase]["outputs"] for phase in ("producer", "auditor")}


def certify(demands, cap, audit):
    impossible = [(age, stop) for age, stop in demands if not stop and age >= cap]
    events = sorted(set(demands)-set(impossible))
    if audit:
        intervals = sorted(((1, min(age, cap)) if stop else (age+1, cap) for age, stop in events),
                           key=lambda bounds: bounds[1])
        chosen = []
        for low, high in intervals:
            if not chosen or chosen[-1] < low:
                chosen.append(high)
    else:
        stop_by = min((min(age, cap) for age, stop in events if stop), default=None)
        continue_through = max((age for age, stop in events if not stop), default=0)
        chosen = [stop_by] if stop_by is not None else []
        if continue_through and (stop_by is None or continue_through >= stop_by):
            chosen.append(cap)
    assert all(1 <= n <= cap for n in chosen)
    assert all(any((age >= n) == stop for n in chosen) for age, stop in events)
    return chosen, sorted(impossible)


def demands_from(view):
    cells, by_kind = defaultdict(Counter), defaultdict(Counter)
    groups, counts = set(), Counter()
    records = []
    for row in view["records"]:
        for target in row.get("targets", []):
            index, _, _, length, kind, *detail = target
            counts[kind] += 1
            if kind not in GAPS:
                assert kind in ("ABSENT_START", "COMPLETE")
                continue
            offset, state, glyph, stop = detail
            a, b, age_before = state
            assert 0 <= offset == age_before < length and stop == (offset == length-1)
            if kind == prior.FIRST:
                assert offset == 0
            if kind == "LATER_EMISSION":
                assert offset > 0
            if kind in ("STOP", "CONTINUE"):
                assert (kind == "STOP") == stop
            age = age_before+1
            cell = a, b, glyph
            cells[cell][age, stop] += 1
            by_kind[cell][kind] += 1
            groups.add(row["group"])
            records.append([row["source_index"], index, row["group"], kind, *cell, age, stop])
    assert dict(counts) == view["support"]["counts"] and counts.total() == view["support"]["parsed"]
    assert sum(c.total() for c in cells.values()) == len(records)
    return cells, by_kind, groups, counts, records


def analyze(view, expected, audit):
    assert view["support"] == expected["support"]
    cells, by_kind, groups, counts, records = demands_from(view)
    cap = max(age for c in cells.values() for age, _ in c)+1 if cells else 1
    certificates, totals = [], Counter()
    for cell, demands in sorted(cells.items()):
        kinds = by_kind[cell]
        absent_glyph = prior.FIRST in kinds or prior.POST[0] in kinds
        assert not absent_glyph or not {"STOP", "CONTINUE"}.intersection(kinds)
        unrestricted, unreachable = certify(demands, cap, audit)
        assert not unreachable
        bounded, impossible = certify(demands, 8, audit)
        totals["unrestricted_minimum"] += len(unrestricted)
        totals["ceiling8_feasible_subset_minimum"] += len(bounded)
        totals["ceiling8_impossible_cells"] += bool(impossible)
        totals["ceiling8_impossible_occurrences"] += sum(demands[k] for k in impossible)
        totals["missing_glyph_cells"] += absent_glyph
        totals["missing_action_only_cells"] += not absent_glyph
        totals["two_tablet_cells"] += len(unrestricted) == 2
        certificates.append(dict(address_glyph=list(cell), kinds=dict(kinds),
                                 requests=[[age, stop, n] for (age, stop), n in sorted(demands.items())],
                                 unrestricted=unrestricted, ceiling8_feasible_subset=bounded,
                                 ceiling8_impossible=[[age, stop, demands[age, stop]] for age, stop in impossible]))
    assert totals["unrestricted_minimum"] == len(cells)+totals["two_tablet_cells"]
    support = dict(first_zeros=len(records), groups=len(groups), cells=len(cells),
                   absent=counts["ABSENT_START"], complete=counts["COMPLETE"], fixed_cap=8, finite_search_cap=cap)
    passes = len(records) >= 500 and len(groups) >= 20
    return dict(support=support, passes=passes, totals=dict(totals),
                records=dict(zeros=records, certificates=certificates))


def evaluate(read, phase, audit):
    receipt = base.load(SEAL)[phase]
    old = read(f"results/E1452/{phase}.json.gz")
    assert old["outcome"] == receipt["outcome"] == ["POST_START_GAP", "DOWNSTREAM_DOMINANT", "EMISSION_DOMINANT"]
    views = {v: analyze(old["views"][v], receipt["views"][v], audit) for v in base.VIEWS}
    if not all(d["passes"] for d in views.values()):
        outcome = ["UNASSESSABLE_SUPPORT"]
    else:
        stats = [d["totals"] for d in views.values()]
        outcome = ["SUBSTANTIAL_ADDITIONS"] if all(s["unrestricted_minimum"] > 60 for s in stats) else []
        if all(s["ceiling8_impossible_occurrences"] for s in stats):
            outcome.append("CEILING8_INFEASIBLE")
        outcome = outcome or ["UNRESOLVED"]
    return dict(views=views, outcome=outcome)


def selfcheck(audit):
    possible = [(age, stop) for age in range(1, 5) for stop in (False, True)]
    for size in range(len(possible)+1):
        for demands in combinations(possible, size):
            for cap in (3, 5):
                chosen, impossible = certify(demands, cap, audit)
                expected_impossible = [d for d in demands if not d[1] and d[0] >= cap]
                assert impossible == expected_impossible
                required = set(demands)-set(impossible)
                feasible_sizes = [n for n in range(cap+1) if any(
                    all(any((age >= threshold) == stop for threshold in combo) for age, stop in required)
                    for combo in combinations(range(1, cap+1), n))]
                assert len(chosen) == min(feasible_sizes)
    assert certify([(3, False), (4, True)], 8, audit) == ([4], [])
    assert certify([(4, False), (4, True)], 8, audit) == ([4, 8], [])


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: exhaustive threshold cover and ceiling checks passed")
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
            base.near(result, base.readgz(p), "published shelf first-zero additive bound")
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
