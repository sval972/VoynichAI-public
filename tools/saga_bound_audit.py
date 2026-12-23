"""Independent exhaustive check from the published anonymous seed/provenance tables."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import sys


def verify(design,rows):
    seeds = design["seeds"]
    weights = {int(w):set(a[0] for a in sources) for w,sources in design["provenance"].items()}
    assert set(weights)==set(r["identity"] for r in rows)
    counts = [0,0]
    maxima = [[0,0],[0,0]]
    eligible = [0,0]
    for mask in range(1,1<<len(seeds)):
        keep = [s for j,s in enumerate(seeds) if mask>>j&1]
        dx = [v["target"][2]-u["target"][2] for u,v in zip(keep,keep[1:])]
        dy = [v["donor"][2]-u["donor"][2] for u,v in zip(keep,keep[1:])]
        assert all(x>0 for x in dx)
        if any(y<=0 for y in dy):
            continue
        chosen = set(s["seed"] for s in keep)
        types = {i for i,v in weights.items() if v & chosen}
        held = [r for r in rows if r["identity"] in types]
        attribution = Counter(p for i in types for p in {seeds[j]["target"][0][:-1] for j in weights[i]&chosen})
        meets = len(held)>=250 and len(types)>=25 and len({r["prediction"] for r in held})>=20 and len(
            {r["group"] for r in held})>=8 and min(len({s[k][0][:-1] for s in keep}) for k in
            ("donor","target"))>=3 and 2*max(attribution.values(),default=0)<=len(types)
        for mode in [0,1]:
            if mode and any(y*4<x or y>x*4 for x,y in zip(dx,dy)):
                continue
            counts[mode]+=1
            maxima[mode] = [max(maxima[mode][0],len(types)),max(maxima[mode][1],len(held))]
            eligible[mode]+=meets
    for i,k in enumerate(["monotone","coherent"]):
        r = design[k]
        assert (counts[i],*maxima[i],eligible[i])==(r["chains"],r["max_weight"]["types"],
                r["max_rows"]["rows"],r["eligible"])
        assert Fraction(r["max_weight"]["scenario"])==Fraction(944,1000)*Fraction(maxima[i][0],len(weights))
    return counts,maxima,eligible


if __name__=="__main__":
    d = Path(sys.argv[1])
    print(verify(json.loads((d/"revision_feasibility.json").read_bytes()),json.loads((d/"forecasts.json").read_bytes())))
