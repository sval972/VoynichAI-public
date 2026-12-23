"""Replay the frozen descriptive ink check from the first observer records."""
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from visconti_shape_fixture import ORDERS


ROOT = Path("results/feasibility/visconti_shape_20261130")


def hulls(row):
    elements = row["elements"]
    if row["clip"] or row["illegible"] or row["anchor"] not in range(len(elements)):
        return []
    hull = set()
    for path in row["paths"]:
        if sorted(i for group in path for i in group) != list(range(len(elements))):
            return []
        group = next(g for g in path if row["anchor"] in g)
        hull.add((min(elements[i][1] for i in group), max(elements[i][2] for i in group)))
    return sorted(hull)


def consistent(left, right):
    def covered(a, b):
        return all(any(max(abs(x-u), abs(y-v)) <= 8 for u,v in b) for x,y in a)
    return bool(left and right and covered(left,right) and covered(right,left))


def grade():
    key_lines = (ROOT/"K.md").read_text(encoding="utf8").splitlines()
    codes = [s.split("|")[2].strip() for s in key_lines if s.startswith("| ") and s[2].isdigit()]
    key = dict(zip(ORDERS["K"],codes,strict=True))
    assert key == dict(a="D",b="D",c="S",d="S",e="P",f="P")
    first, results = {}, {}
    for role in ("R","S"):
        groups = defaultdict(list)
        rows = json.loads((ROOT/(role+".json")).read_bytes())
        for i,(site,row) in enumerate(zip(ORDERS[role],rows,strict=True),1):
            assert row["id"] == i
            groups["b" if site=="g" else site].append(row)
        first[role] = {site:reads[0] for site,reads in groups.items()}
        calls = {s:r["motif"] if not r["clip"] and not r["illegible"] else "U"
                 for s,r in first[role].items()}
        pairs = {}
        for x,y in product("ace","bdf"):
            observed = None
            if calls[x] in {"P","D","S"} and calls[y] in {"P","D","S"}:
                observed = calls[x] == calls[y]
            pairs[x+y] = dict(like=key[x]==key[y], observation=observed)
        repeats = {s:dict(motif=calls[s]==v[1]["motif"] and not v[1]["illegible"] and not v[1]["clip"],
                          boundary=consistent(hulls(v[0]),hulls(v[1]))) for s,v in groups.items() if len(v)==2}
        results[role] = dict(key_agreement=sum(calls[s]==v for s,v in key.items()),pairs=pairs,repeats=repeats,
                             hulls={s:hulls(r) for s,r in first[role].items()})

    joint = {}
    for s in key:
        r,t = first["R"][s],first["S"][s]
        u,v = [Counter(e[0] for e in row["elements"]) for row in (r,t)]
        hs = [hulls(row) for row in (r,t)]
        joint[s] = dict(feature_intersection=sum((u&v).values()),feature_union=sum((u|v).values()),
                        motif=all(row["motif"]==key[s] and not row["clip"] and not row["illegible"]
                                  for row in (r,t)),boundary=consistent(*hs),
                        left_extent_spread=[max(x for x,_ in h)-min(x for x,_ in h) if h else None for h in hs])
    return dict(readers=results,joint=joint)


if __name__=="__main__":
    print(json.dumps(grade(),indent=2))
