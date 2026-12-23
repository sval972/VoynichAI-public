"""Reserve source roles and seeds, then test fit/assessment isolation on invented books."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean
from src.statistics.campaign_books import WORKS,seed_for
from src.statistics.campaign_calibration import FIT,PANELS,delta,distances
from tools.phase1_full_cost import BASE


def select_setting(query,bank,scales):
    # Accept only the twelve fitting measurements at this interface.
    assert set(query)==set(FIT) and set(scales)==set(FIT)
    cost={}
    for setting,samples in bank.items():
        assert samples and all(set(s)==set(FIT) for s in samples)
        values=[delta(k,query[k],s[k]) for s in samples for k in FIT]
        if any(v is None for v in values):return None
        cost[setting]=mean(v/scales[k] for v,k in zip(values,list(FIT)*len(samples)))
    low=min(cost.values())
    best=[s for s,v in cost.items() if v==low]
    return best[0] if len(best)==1 else None


def rehearsal(w):
    def form(kind):
        obj=json.loads((BASE/f"{kind}_{w}.json").read_bytes())
        return {"statistics":obj["joint"],"omissions":[v["joint"] for v in obj["omissions"]],
                "lines":obj["lines"],"groups":obj["groups"],"openings":obj["openings"],
                "predictive_support":{"25":{"groups":eligible_opening_groups(kind,w)}}}
    a,b=form("finite"),form("open")
    fit=lambda row:{k:row["statistics"][str(k)] for k in FIT}
    scales={k:1 for k in FIT}
    bank={"finite":[fit(a)],"open":[fit(b)]}
    assert select_setting(fit(a),bank,scales)=="finite"
    assert select_setting(fit(a),{"a":[fit(a)],"b":[fit(a)]},scales) is None
    # Two instruments share the identical fit fields but have opposite held data.
    mixed={**b,"statistics":{**b["statistics"],**{str(k):v for k,v in fit(a).items()}}}
    assert select_setting(fit(mixed),bank,scales)=="finite"
    cases={}
    all_scales={k:1 for k in range(1,28)}
    for panel,domains in PANELS.items():
        assert set(FIT).isdisjoint(sum(domains,()))
        same=distances(a,[a],all_scales,domains,w)
        other=distances(mixed,[a],all_scales,domains,w)
        assert same["scores"]==[0]*5 and all(s>0 for s in other["scores"])
        cases[panel]=other["scores"]
    return cases


def eligible_opening_groups(kind,w):
    from tools.phase1_full_cost import make_book
    from src.statistics.campaign_books import observation
    _,openings=observation(make_book(kind),w)
    return len({r["group"] for r in openings})


def plan():
    inventory=json.loads((BASE.parent/"work_inventory.json").read_bytes())["works"]
    reservations={w:[4256,inventory[w]["words"]//2] for w in WORKS}
    settings={"naibbe":3,"timm":3,"grille":2,"coordinate":1,"abbreviate":1,"plain":1}
    seeds=[]
    for fold in range(4):
        for stage,n in (("reference",12),("band",6),("challenge",10)):
            for i in range(n):
                # Pair all text-bearing families and both parameter methods on one draw.
                seeds.append({"fold":fold,"stage":stage,"index":i,"seed":seed_for("B3-stage-only-v1",fold,stage,i)})
    assert len({r["seed"] for r in seeds})==112
    java=[1+(r["seed"]%9999) for r in seeds]
    # The forecast is not drawn here. Java's bounded seed space needs explicit disclosure.
    per_family={f:28+12-12//n for f,n in settings.items()}
    per_family["delete"]=16
    results=dict(work_regions_zero_based_half_open=reservations,rotations=[
        dict(reference=WORKS[i],calibration=WORKS[(i+1)%4],challenge=WORKS[(i+2)%4]) for i in range(4)],
        planned_seeds=seeds,effective_java_seed_duplicates=sum(n-1 for n in Counter(java).values()),
        distinct_books_per_family_rotation=per_family,cost_ceiling_seconds_per_candidate_rotation=1200,
        missing_family_only_seconds_per_rotation=685,study_cpu_ceiling_seconds=4*(6*1200+685),
        memory_ceiling_per_process_mib=512,output_ceiling_per_family_rotation_mib=64,
        invented_fit_score_checks={w:rehearsal(w) for w in ("IT","ZL")})
    raw=(json.dumps(results,sort_keys=True,indent=2)+"\n").encode()
    out=BASE/"planning.json"
    if out.exists():assert out.read_bytes()==raw
    else:out.write_bytes(raw)
    print(sha256(raw).hexdigest(),per_family,results["effective_java_seed_duplicates"])


if __name__=="__main__":
    plan()
