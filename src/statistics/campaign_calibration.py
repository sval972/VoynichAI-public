"""Fixed-fit recovery, adequacy and folio-block stability for the E2359 challenge."""
from itertools import combinations
from math import isfinite
from statistics import mean, median

from src.statistics.campaign_scoring import FULL, REDUCED, joint_distance

ROSTER=("naibbe","abbreviate","timm","grille","coordinate","plain")
PANELS={"full":FULL,"reduced":REDUCED}
PMFS={3,4,9,10,11,12}
FIT=tuple(range(1,13))


def delta(index,left,right):
    if left is None or right is None:
        return None
    if index in PMFS:
        return sum(abs(left.get(key,0)-right.get(key,0)) for key in left.keys()|right.keys())/2
    if index==13:
        if set(left)!=set(right) or len(left)!=6:
            return None
        return mean(abs(left[key]-right[key]) for key in left)
    return abs(left-right)


def differences(a,b,indices):
    return {k:delta(k,a.get(str(k)),b.get(str(k))) for k in indices}


def scales(references):
    # Equal family weights and equal weights across all within-family reference pairs.
    result={}
    for k in range(1,28):
        per_family=[]
        for family in references.values():
            rates=[delta(k,a["statistics"][str(k)],b["statistics"][str(k)]) for a,b in combinations(family,2)]
            if not rates or None in rates:
                break
            per_family.append(mean(rates))
        if len(per_family)==len(references):
            result[k]=max(1e-8,mean(per_family))
    return result


def closest(target,reference,scale):
    if any(k not in scale for k in FIT):
        return None
    distances=[]
    for i,sample in enumerate(reference):
        ds=differences(target["statistics"],sample["statistics"],FIT)
        if any(v is None for v in ds.values()):
            continue
        distances.append((mean(ds[k]/scale[k] for k in FIT),i))
    return min(distances)[1] if distances else None


def support(sample,witness,domains):
    if sample["lines"]<.70*{"ZL":1110,"IT":2538}[witness] or sample["groups"]<12:
        return False
    if domains==FULL and (sample["openings"]<60 or sample["predictive_support"]["25"]["groups"]<12):
        return False
    return True


def distances(target,reference,scale,domains,witness):
    selected=closest(target,reference,scale)
    if selected is None or not support(target,witness,domains):
        return None
    sample=reference[selected]
    if not support(sample,witness,domains):
        return None
    metrics=tuple(k for domain in domains for k in domain)
    views=[target["statistics"],*target["omissions"]]
    refs=[sample["statistics"],*sample["omissions"]]
    deltas=[differences(a,b,metrics) for a,b in zip(views,refs,strict=True)]
    scores=[joint_distance(d,scale,domains) for d in deltas]
    if len(scores)!=5 or any(s is None or not isfinite(s) for s in scores):
        return None
    return dict(reference=selected,scores=scores,discrepancies=deltas[0])


def calibrate(reference,bands,witness):
    scale=scales(reference)
    output={}
    for panel,domains in PANELS.items():
        bounds={}
        variability=[]
        for family in reference:
            rows=[distances(target,reference[family],scale,domains,witness) for target in bands[family]]
            if any(r is None for r in rows):
                continue
            bounds[family]=max(max(r["scores"]) for r in rows)
            variability.extend(max(abs(s-r["scores"][0]) for s in r["scores"][1:]) for r in rows)
        output[panel]=dict(bands=bounds,margin=max(.1,median(variability)) if variability else None)
    return scale,output


def assign(values,settings):
    roster=set(values)
    if not roster or any(v is None for v in values.values()) or set(settings["bands"])!=roster:
        return dict(accepted=[],status="unsupported",adequate=[],wins=[])
    margin=settings["margin"]
    adequate=sorted(k for k,v in values.items() if max(v["scores"])<=settings["bands"][k])
    wins={(a,b) for a in roster for b in roster-{a} if all(
              y-x>margin for x,y in zip(values[a]["scores"],values[b]["scores"],strict=True))}
    leaders=[a for a in adequate if all((a,b) in wins for b in roster-{a})]
    if leaders:
        accepted,status=leaders,"separated"
    else:
        possible=[a for a in adequate if not any((b,a) in wins for b in roster-{a})]
        accepted=possible if len(possible)>1 else []
        status="tie" if accepted else "refusal"
    return dict(accepted=accepted,status=status,adequate=adequate,wins=sorted(wins))
