"""Stateless reader. Only anonymous reference/calibration models and one query enter."""
from math import isfinite
from statistics import median
from src.statistics.campaign_calibration import assign,scales,PANELS
from tools.phase1_whole_work_reader import distance


def finite(tree):
    if isinstance(tree,dict):return all(finite(x) for x in tree.values())
    if isinstance(tree,list):return all(finite(x) for x in tree)
    return tree is None or isinstance(tree,(int,float)) and isfinite(tree)


def schema(p):
    return (isinstance(p,dict) and set(p)=={"statistics","omissions","lines","groups","openings","predictive_support"}
            and isinstance(p["statistics"],dict) and all(str(i) in p["statistics"] for i in range(1,28))
            and isinstance(p["omissions"],list) and len(p["omissions"])==4 and
            all(isinstance(p[n],int) and p[n]>=0 for n in ("lines","groups","openings"))
            and isinstance(p["predictive_support"],dict) and isinstance(p["predictive_support"].get("25"),dict)
            and isinstance(p["predictive_support"]["25"].get("groups"),int) and
            all(isinstance(o,dict) for o in p["omissions"]) and finite(p))


def train(banks,calibration,w,domain):
    # Only the offered families enter this model; no scale or band from a removed
    # family survives. Inputs to this step contain no query or challenge key.
    if set(banks)!=set(calibration) or any(not vals or any(not rows or not all(map(schema,rows))
           for rows in vals.values()) for vals in banks.values()):
        return dict(fault="incomplete reference bank")
    scale=scales({f:[r for rows in group.values() for r in rows] for f,group in banks.items()})
    bands={};variations=[]
    for f,rows in calibration.items():
        if not rows or not all(map(schema,rows)):return dict(fault="incomplete calibration bank")
        cs=[distance(q,banks[f],scale,w,domain) for q in rows]
        if any(c is None for c in cs):return dict(fault="unavailable calibration band")
        bands[f]=max(max(c["scores"]) for c in cs)
        variations.extend(max(abs(v-c["scores"][0]) for v in c["scores"][1:]) for c in cs)
    return dict(scale=scale,bands=bands,margin=max(.1,median(variations)))


def read_one(query,banks,model,w,panel):
    def unavailable(reason):
        return dict(status="unassessable",accepted=[],reason=reason,evidence={})
    if not schema(query):return unavailable("incomplete query")
    if "fault" in model:return unavailable(model["fault"])
    if set(banks)!=set(model["bands"]):return unavailable("absent band")
    values={f:distance(query,bank,model["scale"],w,PANELS[panel]) for f,bank in banks.items()}
    if any(v is None for v in values.values()):return unavailable("unresolved setting or missing measurement")
    outcome=assign(values,model)
    return dict(status=outcome["status"],accepted=outcome["accepted"],reason=None,
                evidence={f:dict(scores=v["scores"],setting=v["setting"],band=model["bands"][f])
                          for f,v in values.items()},margin=model["margin"])
