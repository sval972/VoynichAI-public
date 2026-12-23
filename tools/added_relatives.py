"""Account for distinct relatives newly admitted by one fixed unit convention."""
import csv
import gzip
import io
from collections import defaultdict
from fractions import Fraction
from itertools import product

from tools.E2211 import estimate

VIEWS = ("IT_EVA", "ZL_EVA")
MODELS = ("POOL_BASE", "PROFILE_FRESH", "POST_EVENT_IDENTITY")
COLUMNS = ("fit_view observed_view group records model cohort all_pairs observed_typed "
           "observed_broad generated_typed generated_broad").split()
SEED = 2243100
MARGIN = .005
GUARD = 1e-9


def ledger(raw, audit=False):
    """Reduce every fixed cohort to exact integer sums, checking source geometry."""
    with gzip.open(io.BytesIO(raw), "rt", encoding="ascii", newline="") as stream:
        table = csv.DictReader(stream, delimiter="\t")
        assert table.fieldnames == COLUMNS
        books = defaultdict(dict)
        observations = {}
        for row in table:
            assert set(row) == set(COLUMNS)
            fit, view, group, model = (row[k] for k in ("fit_view","observed_view","group","model"))
            assert fit in VIEWS and view in VIEWS and model in MODELS and group
            records, draw, den, ot, ob, gt, gb = (int(row[k]) for k in
                ("records","cohort","all_pairs","observed_typed","observed_broad","generated_typed","generated_broad"))
            assert records > 0 and 0 <= ot <= ob <= den and 0 <= gt <= gb <= den
            assert observations.setdefault((view,group),(records,den,ot,ob)) == (records,den,ot,ob)
            key = (fit,view,group,model)
            assert 0 <= draw < 19 and draw not in books[key]
            books[key][draw] = (gt,gb)
    groups = sorted({g for v,g in observations})
    assert len(groups) == 43
    assert set(books) == set(product(VIEWS,VIEWS,groups,MODELS))
    assert all(sum(observations[v,g][0] for g in groups) == 679 for v in VIEWS)
    reduced = {}
    for (fit,view,group,model), draws in sorted(books.items()):
        assert set(draws) == set(range(19))
        records,den,ot,ob = observations[view,group]
        typed = 19*ot - sum(t for t,b in draws.values())
        broad = 19*ob - sum(b for t,b in draws.values())
        if audit:
            added = sum((ob-ot)-(draws[i][1]-draws[i][0]) for i in range(19))
        else:
            added = 19*(ob-ot) - sum(b-t for t,b in draws.values())
        assert broad == typed + added
        for gt,gb in draws.values():
            assert ob-gb == (ot-gt) + ((ob-ot)-(gb-gt))
        cell = fit+"__"+view
        reduced.setdefault(cell,{}).setdefault(model,{})[group] = {
            "records": records, "all_pairs": den, "observed_added": ob-ot,
            "typed_residual_numerator":typed, "broad_residual_numerator":broad,
            "added_residual_numerator":added, "cohorts":19}
    return reduced


def envelope(worlds, audit=False):
    keys = sorted(worlds)
    groups = sorted(worlds[keys[0]])
    assert all(set(worlds[k]) == set(groups) for k in keys)
    bounds = {}
    for side, choose in (("floor",min),("ceiling",max)):
        values = {g:float(choose(worlds[k][g] for k in keys)) for g in groups}
        bounds[side] = estimate(values,SEED,MARGIN,audit)
    lo,hi = bounds["floor"],bounds["ceiling"]
    if lo["status"] == "POSITIVE":
        status = "ADDITIONAL_SHORTFALL"
    elif hi["status"] == "NEGATIVE":
        status = "ADDITIONAL_OVERPREDICTION"
    elif lo["status"] == hi["status"] == "EQUIVALENT":
        status = "ADDITIONAL_WITHIN_BAND"
    else:
        status = "OPEN"
    return dict(status=status, **bounds, floor_lower_above_margin=lo["range"][0]>MARGIN+GUARD)


def assess(reduced,audit=False):
    result = {}
    for model in MODELS:
        worlds = {}
        support = {}
        for cell,models in sorted(reduced.items()):
            rows = models[model]
            support[cell] = dict(groups=len(rows), records=sum(r["records"] for r in rows.values()),
                opportunities=sum(r["all_pairs"]>0 for r in rows.values()),
                added=sum(r["observed_added"] for r in rows.values()))
            worlds[cell] = {g:Fraction(r["added_residual_numerator"],19*r["all_pairs"]) if r["all_pairs"] else Fraction(0)
                            for g,r in rows.items()}
        ok = all(s["groups"]>=20 and s["opportunities"]>=20 and s["records"]>=200 and s["added"]>=50 for s in support.values())
        if not ok:
            result[model] = dict(status="INSUFFICIENT_SUPPORT",support=support)
            continue
        coherent = {k:estimate({g:float(x) for g,x in v.items()},SEED,MARGIN,audit) for k,v in worlds.items()}
        result[model] = dict(**envelope(worlds,audit),coherent=coherent,support=support)
    return result
