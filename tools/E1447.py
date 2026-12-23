"""Test terminal-y placement at fixed preceding spellings and q cues."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import comb, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import q_prefix_conditioning as exact
from src.statistics.hypergeometric_recurrence_reference import recurrence_weights
from tools import E1416 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1447"
REG = "data/metadata/E1447_registration.json"
CAP = prior.CAP


def sources():
    return {phase: prior.prior.sources() for phase in ("producer", "auditor")}


def projection(frame, audit):
    groups, counters, records = {}, defaultdict(Counter), []
    raw = Counter()
    empty = 0
    for line in frame:
        row = {k: line[k] for k in ("source_index", "locus", "page", "group", "fold")}
        records.append(row)
        words = line["line"].split(" ")
        items = row["junctions"] = []
        for i, (left, right) in enumerate(zip(words, words[1:]), 1):
            y, q = left.endswith("y"), right.startswith("q")
            remainder = left[:len(left)-int(y)] if audit else left.removesuffix("y")
            role = "SECOND" if i == 1 else "LAST" if i == len(words)-1 else "INTERIOR"
            digest = sha256(remainder.encode()).hexdigest()
            items.append([i, role, digest, y, q, not remainder])
            if not remainder:
                empty += 1
                continue
            assert remainder[0] == left[0] and (remainder+"y")[0] == left[0]
            key = row["page"], remainder, role
            assert groups.setdefault(key, row["group"]) == row["group"]
            label = ("last_" if q else "interior_")+("m" if y else "r")
            counters[key][label] += 1
            raw[label] += 1
    strata = []
    for (page, remainder, role), counts in sorted(counters.items()):
        cells = {k: counts[k] for k in exact.CELLS}
        n = sum(cells.values())
        q = cells["last_r"]+cells["last_m"]
        y = cells["interior_m"]+cells["last_m"]
        variable = max(0, y+q-n) < min(q, y)
        strata.append(dict(context=[page, sha256(remainder.encode()).hexdigest(), role],
                           group=groups[page, remainder, role], counts=cells, n=n, variable=variable))
    coverage = exact.support(strata) | dict(empty=empty, raw={k: raw[k] for k in exact.CELLS},
                                            lines=len(records), source_junctions=raw.total()+empty)
    return records, strata, coverage


def reference(strata):
    mass, observed, expected, denominator, odds = {0: Fraction(1)}, 0, Fraction(0), 1, Fraction(1)
    fixed = 0
    for s in strata:
        n, c = s["n"], s["counts"]
        q, y = c["last_r"]+c["last_m"], c["interior_m"]+c["last_m"]
        hits = c["last_m"]
        observed += hits
        expected += Fraction(q*y, n)
        denominator *= comb(n, y)
        row = recurrence_weights(n, q, y)
        if len(row) == 1:
            fixed += row[0][0]
            continue
        odds *= Fraction(2**hits)/sum(p*2**i for i, p in row)
        new = defaultdict(Fraction)
        for a, pa in mass.items():
            for b, pb in row:
                new[a+b] += pa*pb
        mass = new
    lo, hi = min(mass), max(mass)
    weights = [mass[a]*denominator for a in range(lo, hi+1)]
    assert sum(mass.values()) == 1 and all(w.denominator == 1 for w in weights)
    assert sum((a+fixed)*p for a, p in mass.items()) == expected
    return dict(observed=observed, expected=exact.rational(expected), excess=exact.rational(observed-expected),
                upper_tail=exact.rational(sum(p for a, p in mass.items() if a+fixed >= observed)),
                lower_tail=exact.rational(sum(p for a, p in mass.items() if a+fixed <= observed)),
                likelihood_ratio_or2=exact.rational(odds),
                log2_likelihood_ratio_or2=log2(odds.numerator)-log2(odds.denominator),
                distribution=dict(offset=lo+fixed, weights=[str(w.numerator) for w in weights], denominator=str(denominator)))


def evaluate(read, phase, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views, by_view = {}, {}
    for view in base.VIEWS:
        frame = read(prior.prior.corpus.frame_path(view))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        rows, strata, support = projection(frame, audit)
        views[view] = dict(records=dict(junctions=rows, strata=strata), support=support)
        by_view[view] = strata
    if not all(d["support"]["ready"] for d in views.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views=views)
    measure = reference if audit else exact.measure
    for v, data in views.items():
        result = measure(by_view[v])
        data["records"]["distribution"] = result.pop("distribution")
        data["effect"] = result
    effects = [data["effect"] for data in views.values()]
    adjusted = exact.holm([Fraction(e["upper_tail"]["exact"]) for e in effects])
    ratios = [Fraction(e["likelihood_ratio_or2"]["exact"]) for e in effects]
    for e, p in zip(effects, adjusted, strict=True):
        e["upper_adjusted"] = exact.rational(p)
    if all(r > 1 and p <= Fraction(1, 20) for r, p in zip(ratios, adjusted, strict=True)):
        outcome = "NEIGHBOR_SUPPORTED"
    elif all(r <= 1 for r in ratios):
        outcome = "FIXED_OR2_UNSUPPORTED"
    else:
        outcome = "INCONCLUSIVE"
    return dict(outcome=outcome, views=views)


def selfcheck(audit):
    frame = [dict(source_index=1, locus="l", page="p", group="g", fold=0, line="ay qor a or y qo")]
    rows, strata, support = projection(frame, audit)
    assert support["empty"] == 1 and support["source_junctions"] == 5
    assert rows[0]["junctions"][0][3:] == [True, True, False]
    assert rows[0]["junctions"][2][3:] == [False, False, False]
    assert rows[0]["junctions"][0][2] == rows[0]["junctions"][2][2]
    measure = reference if audit else exact.measure
    counts = dict(interior_r=2, interior_m=1, last_r=1, last_m=2)
    fixture = [dict(n=6, counts=counts), dict(n=6, counts=counts)]
    outcome = measure(fixture)
    assignments = list(combinations(range(6), 3))
    mass = Counter(sum(i < 3 for i in a)+sum(i < 3 for i in b) for a in assignments for b in assignments)
    assert outcome["distribution"] == dict(offset=0, weights=[str(mass[i]) for i in range(7)], denominator="400")
    assert outcome["excess"]["exact"] == "1" and outcome["observed"] == 4
    tilt = sum(w*2**i for i, w in mass.items())
    assert outcome["likelihood_ratio_or2"]["exact"] == str(Fraction(2**4*400, tilt))


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: first-sign preservation and exact conditional weights checked")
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
            base.near(result, base.readgz(p), "fixed preceding base y placement")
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
