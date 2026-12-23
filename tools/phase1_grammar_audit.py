"""Read sealed grades only after all anonymous calls have been committed."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import isclose,isfinite
from pathlib import Path


def read(path):
    return json.loads(path.read_bytes())


def independent_call(options, method):
    distances = {}
    for label, option in options.items():
        d = option["measures"][method]
        if d["distance"] is None or d["limit"] is None:
            return None
        if not all(isfinite(d[k]) and d[k]>=0 for k in ("limit","distance")):
            raise ValueError("invalid distance")
        distances[label] = d["distance"]
    winners = [k for k,v in distances.items() if
               all(v+.25 < other for h,other in distances.items() if h!=k)
               and v <= options[k]["measures"][method]["limit"]]
    if len(winners)>1:
        raise ValueError("nonunique winner")
    return next(iter(winners),None)


def audit_distances(option):
    ref = option["reference"]
    for method, values in option["measures"].items():
        for role, field in (("held","distance"),("calibration","limit")):
            obs = option[role]
            if min(obs["edges"], ref["edges"])==0 or (method!="edges" and not min(obs["novel"],ref["novel"])):
                assert values[field] is None
                continue
            terms = []
            for k, inv in (("edits",50),("repeats",200)):
                terms.append(inv*abs(obs[k]/obs["edges"]-ref[k]/ref["edges"]))
                if method!="edges":
                    model = option["generated"]["char" if method=="char" else "slot"]
                    terms.append(inv*abs(obs[k]/obs["edges"]-model[k]/model["draws"]))
            if method!="edges":
                cols = ("char_loss","novel_char") if method=="char" else ("gain","novel_gain")
                terms.extend(4*abs(obs[k]-ref[k]) for k in cols)
            result = sum(terms)/len(terms)+(.25 if field=="limit" else 0)
            assert isclose(result,values[field],rel_tol=1e-12,abs_tol=1e-12)


def audit(base):
    views = ("primary","renamed","ranks")
    paths = [base/("a1_calls_"+v+".json") for v in views]
    pins = [sha256(p.read_bytes()).hexdigest() for p in paths]
    assert pins[0]==pins[1]
    calls = [read(p) for p in paths]
    assert read(base/"calls_commitment.json")==dict(zip(views,pins))
    grades = read(base/"a1_custody/grades.json")
    assert len(grades)==120 and all({r["id"] for r in grades}==set(c) for c in calls)
    rows = []
    errors = []
    for view,answers in zip(views,calls):
        by_family = defaultdict(lambda:defaultdict(Counter))
        true_stats = defaultdict(list)
        for g in grades:
            item = answers[g["id"]]
            assert set(item["options"])==set(g["families"])
            for option in item["options"].values():
                audit_distances(option)
            condition = "present" if g["drop"] is None else ("absent" if g["drop"]==g["held"] else "other_removed")
            for method,call in item["calls"].items():
                assert call == independent_call(item["options"],method)
                outcome = "abstain" if call is None else ("correct" if g["families"][call]==g["held"] else "wrong")
                by_family[g["held"]][method][condition+"_"+outcome] += 1
                if outcome=="wrong":
                    errors.append(dict(view=view,work=g["book"],held=g["held"],drop=g["drop"],
                                       method=method,called=g["families"][call]))
            if condition=="present":
                h, = [h for h,f in g["families"].items() if f==g["held"]]
                true_stats[g["held"]].append(dict(work=g["book"],**item["options"][h]))
        for family,methods in by_family.items():
            assert all(sum(n for k,n in stats.items() if k.startswith("present_"))==4
                       and sum(n for k,n in stats.items() if k.startswith("absent_"))==4
                       and sum(n for k,n in stats.items() if k.startswith("other_removed_"))==16
                       for stats in methods.values())
            primary = methods["slot_gain"]
            passes = (primary["present_correct"]>=3 and primary["present_wrong"]==0
                      and primary["absent_wrong"]==0
                      and all(primary["present_correct"]>methods[m]["present_correct"]
                              for m in ("edges","char"))
                      and all(t["held"]["novel_gain"] is not None and
                              min(t["held"]["gain"],t["held"]["novel_gain"])>=.10
                              for t in true_stats[family]))
            rows.append(dict(view=view,family=family,counts=methods,panels=true_stats[family],
                             criterion=passes))
    nominated = [r["family"] for r in rows if r["view"]=="primary" and all(
        t["criterion"] for t in rows if t["family"]==r["family"])]
    return dict(rows=rows,errors=errors,passes_all_views=nominated,call_digests=dict(zip(views,pins)))
