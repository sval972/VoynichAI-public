"""Test cross-Currier prediction of conditional q/y odds on frozen TRAIN strata."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.conditional_layout import distribution
from src.statistics.hypergeometric_recurrence_reference import recurrence_weights
from tools import E1385 as runtime

base, archive = runtime.base, runtime.archive
OUT = "results/E1386"
REG = "data/metadata/E1386_registration.json"
META = "results/E1142/v1/metadata_frame.json"
SEAL = "results/E1109/manifest.json"
LABELS = ("A", "B")
GRID = tuple(range(-2, 5))
PUBLISHED = {"ZL_EVA": (3932, 5000, 94, 420, 33.943611),
             "IT_EVA": (8787, 12676, 273, 1598, 102.495824)}


def path_for(view):
    return f"results/E1109/v1/{view}/strata.json.gz"


def sources():
    seal = base.load(SEAL)
    assert seal["audit_passed"]
    digest = base.load("data/metadata/E1317_registration.json")["sources"]["producer"][META]
    return {META: digest} | {path_for(v): seal["bindings"][path_for(v)] for v in base.VIEWS}


def ratios(c, audit):
    n = sum(c.values())
    y, q = c["last_r"]+c["last_m"], c["interior_m"]+c["last_m"]
    if audit:
        masses = recurrence_weights(n, y, q)
    else:
        offset, weights, den, _ = distribution(c)
        masses = [(offset+i, F(w, den)) for i, w in enumerate(weights)]
    assert c["last_m"] in dict(masses)
    values = {}
    for k in GRID:
        odds = F(2)**k
        tilted = [(j, p*odds**j) for j, p in masses]
        normalizer = sum((p for _, p in tilted), F())
        values[k] = odds**c["last_m"]/normalizer
    assert values[0] == 1
    return len(masses) > 1, values


def labels(meta, view, split, folds):
    assert meta["passes"]
    witness = view.split("_")[0]
    joins = [r for r in meta["joins"] if r["view"] == view]
    by_group = defaultdict(int)
    for r in joins:
        g = r["group"]
        assert split[g]["split"] == "train" and r["page"] in split[g]["pages"] and folds[g] == r["fold"]
        by_group[g] += 1
    assert len(joins) == len({r["source_index"] for r in joins}) == len({r["locus"] for r in joins})
    assert set(by_group) <= meta["teachers"][witness].keys()
    result = {}
    for g in sorted(by_group):
        label = meta["teachers"][witness][g]
        record = meta["classification"][f"{witness}:{g}"]
        assert (record["group"], record["source"], record["teacher"]) == (g, witness, label)
        assert record["records"] >= by_group[g]
        if label in LABELS:
            assert record["reason"] == "ALL_KNOWN_SAME" and record["L_codes"] == [label]
            assert record["L_states"] == {"known": record["records"]}
        else:
            assert label is None and record["reason"] == "UNKNOWN_OR_MIXED"
        result[g] = label
    return result


def prepare(strata, annotations, split, folds, view, audit):
    ledger, variable = [], []
    seen = set()
    for i, row in enumerate(strata):
        page, spelling, role = row["context"]
        g, c = row["group"], row["counts"]
        key = (page, tuple(spelling), role)
        assert key not in seen and spelling and role in ("SECOND", "INTERIOR", "LAST")
        seen.add(key)
        assert g in annotations and split[g]["split"] == "train" and page in split[g]["pages"]
        assert set(c) == {"interior_r", "interior_m", "last_r", "last_m"}
        assert all(type(x) is int and x >= 0 for x in c.values()) and row["n"] == sum(c.values()) > 0
        varies, values = ratios(c, audit)
        assert varies == row["variable"]
        entry = dict(ordinal=i, page=page, role=role, group=g, fold=folds[g], label=annotations[g],
                     counts=c, n=row["n"], variable=varies)
        ledger.append(entry)
        if varies:
            variable.append((entry, values))
    totals = (len(ledger), sum(r["n"] for r in ledger), len(variable), sum(r["n"] for r, _ in variable))
    assert totals == PUBLISHED[view][:4]
    anchor = fsum(log_ratio(v[1]) for _, v in variable)
    assert abs(anchor-PUBLISHED[view][4]) < 0.000001
    return ledger, variable, anchor


def log_ratio(r):
    return log2(r.numerator)-log2(r.denominator)


def support(rows):
    return dict(occurrences=sum(r["n"] for r, _ in rows), strata=len(rows),
                groups=len({r["group"] for r, _ in rows}), folds=len({r["fold"] for r, _ in rows}))


def select(scores):
    top = max(scores.values())
    return min((k for k in GRID if top-scores[k] <= 1e-9), key=lambda k: (abs(k), k))


def fit(cells, fold, audit):
    rows = [values for r, values in cells if r["fold"] != fold]
    if audit:
        total = {k: log_ratio(multiply(values[k] for values in rows))-k*k/2 for k in GRID}
    else:
        total = {k: fsum(log_ratio(values[k]) for values in rows)-k*k/2 for k in GRID}
    return select(total), {str(k): total[k] for k in GRID}


def multiply(values):
    result = F(1)
    for value in values:
        result *= value
    return result


def evaluate_view(ledger, variable, anchor, audit, index):
    cohorts = {label: [(r, p) for r, p in variable if r["label"] == label] for label in (*LABELS, None)}
    totals = {label or "UNKNOWN": support(rows) for label, rows in cohorts.items()}
    active = sorted({r["fold"] for label in LABELS for r, _ in cohorts[label]})
    training = {str(f): {label: support([(r,p) for r,p in cohorts[label] if r["fold"] != f])
                for label in LABELS} for f in active}
    passed = all(totals[k]["occurrences"] >= 40 and totals[k]["strata"] >= 8 and totals[k]["groups"] >= 4
                 and totals[k]["folds"] >= 3 for k in LABELS)
    passed = passed and all(s["occurrences"] >= 20 and s["groups"] >= 3 for s0 in training.values() for s in s0.values())
    result = dict(ledger=ledger, support=dict(passes=passed, cohorts=totals, training=training), original_or2=anchor)
    if not passed:
        return result
    fits = {f: {label: fit(cohorts[label], f, audit) for label in LABELS} for f in active}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary, scored = {}, []
    for j, (label, other) in enumerate((LABELS, LABELS[::-1])):
        groups = defaultdict(list)
        for r, values in cohorts[label]:
            own_k, other_k = (fits[r["fold"]][x][0] for x in (label, other))
            effects = {"transfer": values[other_k], "premium": values[own_k]/values[other_k], "or2": values[1]}
            groups[r["group"]].append((r["n"], effects))
            scored.append(dict(ordinal=r["ordinal"], likelihood_ratios={k: str(v) for k, v in effects.items()}))
        summary[label] = {}
        for metric in ("transfer", "premium", "or2"):
            rows = [dict(group=g, glyphs=sum(n for n, _ in rs), gain_bits=fsum(log_ratio(x[metric]) for _, x in rs))
                    for g, rs in sorted(groups.items())]
            summary[label][metric] = sampler(rows, 1386000+2*index+j)["summary"]
    # The wire format uses string keys and array records in both implementations.
    return result | dict(summaries=summary, scored=scored,
                         fits={str(f): {k: list(v) for k, v in rs.items()} for f, rs in fits.items()})


def evaluate(read, audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    meta = read(META)
    views = {v: evaluate_view(*prepare(read(path_for(v)), labels(meta,v,split,folds), split, folds, v, audit), audit, i)
             for i,v in enumerate(base.VIEWS)}
    if not all(r["support"]["passes"] for r in views.values()):
        for r in views.values():
            for field in ("fits", "summaries", "scored"):
                r.pop(field, None)
        return dict(outcome="UNASSESSABLE_SUPPORT", views=views, decisions={}, summaries={})
    summaries = {v: r["summaries"] for v, r in views.items()}

    def positive(s):
        return s["mean"] > .015 and s["low"] > 0

    transfer = all(positive(s[label]["transfer"]) for s in summaries.values() for label in LABELS)
    premium = {label: all(positive(s[label]["premium"]) for s in summaries.values()) for label in LABELS}
    small = all(s[label]["premium"]["low"] >= -.015 and s[label]["premium"]["high"] <= .015
                for s in summaries.values() for label in LABELS)
    decisions = dict(bidirectional_transfer=transfer, cohort_premium=premium, small_premium=small)
    outcome = "DISCRIMINATING_SIGNAL" if transfer or any(premium.values()) or small else "UNRESOLVED"
    return dict(outcome=outcome, views=views, decisions=decisions, summaries=summaries)


def selfcheck(audit):
    c = dict(interior_r=1, interior_m=0, last_r=0, last_m=1)
    var, value = ratios(c, audit)
    assert var and value[1] == F(4,3) and value[-1] == F(2,3)
    reverse = dict(interior_r=0, interior_m=1, last_r=1, last_m=0)
    _, opposite = ratios(reverse, audit)
    rows = [(dict(fold=0), opposite)]*8 + [(dict(fold=1), value)]*8
    a, b = fit(rows,0,audit)[0], fit(rows,1,audit)[0]
    assert a > 0 > b and value[a] > 1 > value[b]
    assert select(dict.fromkeys(GRID, 0)) == 0
    assert all(r == 1 for r in ratios(dict(c, interior_r=0), audit)[1].values())


def main(audit, preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed == sources() and all(base.sha(p) == h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: conditional likelihood, fold isolation and tie checks passed")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    cap = 4*1024**2
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                assert p in allowed and p not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                if p == META:
                    with (ROOT/p).open("rb") as source:
                        blob = source.read(cap+1)
                    assert len(blob) <= cap and sha256(blob).hexdigest() == allowed[p]
                else:
                    blob = archive.read_once(p, allowed[p], cap=cap)
                return json.loads(blob)

            result = evaluate(read,audit)
        assert set(consumed) == set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            base.near(result,base.readgz(p),"conditional cross-Currier transfer")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < cap
        base.write(output,result,True)
        assert time.monotonic()-start < 90
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       support={v: d["support"] for v,d in result["views"].items()},
                       fits={v: {f: {k: x[0] for k,x in rr.items()} for f,rr in d.get("fits", {}).items()}
                             for v,d in result["views"].items()}, summaries=result["summaries"], decisions=result["decisions"],
                       outputs={output:base.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
