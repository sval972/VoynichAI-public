"""Synthetic rehearsal of setting selection, adequacy and paired omissions, without challenge data."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean,median
from src.statistics.campaign_calibration import FIT,FULL,PANELS,assign,delta,scales,support
from src.statistics.campaign_scoring import joint_distance

BASE=Path("results/preparation/phase1")


def centroid(rows):
    out={}
    for k in FIT:
        values=[r["statistics"].get(str(k)) for r in rows]
        if any(v is None for v in values):
            return None
        if isinstance(values[0],dict):
            out[k]={name:mean(v.get(name,0) for v in values) for name in set().union(*values)}
        else:
            out[k]=mean(values)
    return out


def fit(fitting_only,bank,scale):
    assert set(fitting_only)==set(FIT)
    costs={}
    for setting,rows in bank.items():
        center=centroid(rows)
        if center is None or any(k not in scale for k in FIT):return None
        ds=[delta(k,fitting_only[k],center[k]) for k in FIT]
        if None in ds:return None
        costs[setting]=mean(d/scale[k] for d,k in zip(ds,FIT))
    best=[s for s,v in costs.items() if v==min(costs.values())]
    return best[0] if len(best)==1 else None


def distance(query,bank,scale,w,domains):
    selected=fit({k:query["statistics"].get(str(k)) for k in FIT},bank,scale)
    if selected is None or not support(query,w,domains):return None
    results=[]
    for ref in bank[selected]:
        if not support(ref,w,domains):return None
        ds=[]
        for q,r in zip([query["statistics"],*query["omissions"]],[ref["statistics"],*ref["omissions"]],strict=True):
            diffs={k:delta(k,q.get(str(k)),r.get(str(k))) for keys in domains for k in keys}
            value=joint_distance(diffs,scale,domains)
            if value is None:return None
            ds.append(value)
        assert len(ds)==5
        results.append(ds)
    return dict(setting=selected,scores=[mean(block) for block in zip(*results,strict=True)])


def prepare(bank,cal,w,domains):
    scale=scales({f:[r for rows in settings.values() for r in rows] for f,settings in bank.items()})
    variability=[]
    bands={}
    for family,settings in bank.items():
        trials=[distance(r,settings,scale,w,domains) for r in cal[family]]
        if None in trials:continue
        bands[family]=max(max(r["scores"]) for r in trials)
        variability.extend(max(abs(x-r["scores"][0]) for x in r["scores"][1:]) for r in trials)
    return scale,dict(bands=bands,margin=max(.1,median(variability)) if variability else None)


def calls(query,bank,cal,w,domains):
    scale,limits=prepare(bank,cal,w,domains)
    ds={f:distance(query,settings,scale,w,domains) for f,settings in bank.items()}
    return assign(ds,limits),ds


def sample(kind,w,panel):
    d=json.loads((BASE/"full_cost"/f"{kind}_{w}.json").read_bytes())
    return dict(statistics=d[panel],omissions=[r[panel] for r in d["omissions"]],lines=d["lines"],
                groups=d["groups"],openings=d["openings"],predictive_support={"25":{"groups":12}})


def fixture(w,domains):
    # Two previously measured invented books. Additional synthetic offsets in one
    # fit and one held measure give exact, known answers and a conflicting omission.
    def panel(f):
        v=sample("open",w,"joint")
        v["statistics"]["1"]+=f
        for r in [v["statistics"],*v["omissions"]]:r["16"]+=f
        return v
    a,b,c=panel(0),panel(1),panel(2)
    bank={"a":{"base":[a,a],"alt":[c,c]},"b":{"base":[b,b]}}
    cal={"a":[a,c],"b":[b,b]}
    raw=lambda x:(json.dumps(x,sort_keys=True,separators=(",",":"))+"\n").encode()
    offers={"p7":deepcopy(c),"p8":deepcopy(c),"p9":deepcopy(a)}
    offers["p9"]["omissions"][3]["16"]=b["statistics"]["16"]+5
    decisions={}
    for ident,q in offers.items():
        roster=bank if ident!="p8" else {"b":bank["b"]}
        decisions[ident],_=calls(q,roster,cal,w,domains)
    commitment=sha256(raw(decisions)).hexdigest()
    assert decisions["p7"]["accepted"]==["a"] and decisions["p8"]["accepted"]==[]
    assert decisions["p9"]["accepted"]==[]
    _,ds=calls(c,bank,cal,w,domains)
    assert ds["a"]["setting"]=="alt"
    _,ds_changed=calls(offers["p9"],bank,cal,w,domains)
    assert ds_changed["a"]["setting"]=="base"
    fixed={f:{"base":v["base"]} for f,v in bank.items()}
    # A fitted setting is necessary for this invented query to match A exactly.
    _,frozen=calls(c,fixed,cal,w,domains)
    assert ds["a"]["scores"]==[0]*5 and min(frozen["a"]["scores"])>0
    assert fit({k:a["statistics"][str(k)] for k in FIT},{"x":[a],"y":[a]},{k:1 for k in FIT}) is None
    finite=sample("finite",w,"original")
    assert distance(finite,bank["a"],{k:1 for k in range(1,28)},w,domains) is None
    assert distance(sample("finite",w,"joint"),bank["a"],{k:1 for k in range(1,28)},w,domains) is not None
    return dict(commitment=commitment,calls=decisions,correct_setting=ds["a"]["setting"],
                fixed_distances=frozen["a"]["scores"],invented_opening_group_count=12)


if __name__=="__main__":
    out={w:{name:fixture(w,d) for name,d in PANELS.items()} for w in ("IT","ZL")}
    raw=(json.dumps(out,indent=2,sort_keys=True)+"\n").encode()
    p=BASE/"whole_work"/"synthetic_reader.json"
    if p.exists():assert p.read_bytes()==raw
    else:p.write_bytes(raw)
    print(sha256(raw).hexdigest())
