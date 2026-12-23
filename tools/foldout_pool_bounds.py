"""Released geometry and integer summaries only. No access to observations."""
import json
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from math import factorial, prod
from pathlib import Path

BASE = Path("results/preparation/phase1")
D = "f1v f18v f19r f23r f32v f37v f47v".split()  # published E2381 order
PINS = {
    "herbal_geometry.json": "fa679a9803eb8eeb23de9208a671cb54038564ff86a8c559d26ac870f959852b",
    "herbal_word_support/counts.json": "6ffb857617a680ffa1a089654dbf939363821b6f12ff835fc1ca5fd6a758796a",
    "herbal_word_support/roster.json": "ba509b5d16f4d7ca7a5fecf00d75abe07e64285adbda1113d1b3c37ef2ad900b",
}


def read(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest
    return json.loads(raw)


def pools():
    geo, counts, roster = (read(BASE/name, h) for name, h in PINS.items())
    counts = counts["by_side"]
    pages = geo["pages"]
    assert len(pages) == len(counts) == len(roster) == 80
    sheets = {}
    low, high = defaultdict(list), defaultdict(list)
    for p in pages:
        k, s = p["page"], tuple(p["sheet"])
        assert p["split"] in ("train", "validation") and p["individual_canvas"] and p["shared_metadata"]
        assert p["leaf"] in s and max(s) <= 66 and k == "f"+str(p["leaf"])+p["side"]
        for leaf in s:
            assert sheets.setdefault(leaf, s) == s
        a, b = p["records"]
        assert a[0] == "IT" and b[0] == "ZL" and a[1:3] == b[1:3]
        if a[1:3] != ["1", "A"]:
            continue
        common = roster[k]["common"]
        assert all(z[1] in ("P0", "P1") for z in common)
        lower = [max(0, counts[k][w] - sum(z[i+2] for z in common if z[1] == "P1"))
                 for i, w in enumerate(("IT", "ZL"))]
        assert all(0 <= x <= rec[4] for x, rec in zip(lower, (a,b)))
        row = (k, p["leaf"], p["split"][0]+p["side"])
        if min(a[4], b[4]) >= 60:
            high[s].append(row)
            if k in D or min(lower) >= 60:
                low[s].append(row)
    assert len(set(sheets.values())) == 25
    assert set(D) <= {k for group in low.values() for k, _, _ in group}
    return low, high


def signature(group, size):
    assert len(group) == len({leaf for _,leaf,_ in group})
    return (size, tuple(sorted(kind for _,_,kind in group)))


def options(pool, strict):
    by = {}
    for s, rows in pool.items():
        by[s] = Counter(signature(g, len(s) if strict else 0)
                        for i in (1,2) for g in combinations(rows, i)
                        if len({r[1] for r in g}) == i)
    return by


def partition_count(weights, slots):
    # Injective labelled placements by inclusion-exclusion over coincident sheets.
    def recurse(i, bins, terms):
        if i == len(slots):
            return prod((-1)**(m-1)*factorial(m-1)*sum(col)
                        for m, col in zip(bins,terms))
        column = [w[slots[i]] for w in weights]
        total = recurse(i+1, bins+[1], terms+[column])
        for j in range(len(bins)):
            b, t = bins.copy(), terms.copy()
            b[j] += 1
            t[j] = [x*y for x,y in zip(column,t[j])]
            total += recurse(i+1,b,t)
        return total
    return recurse(0, [], []) // prod(factorial(n) for n in Counter(slots).values())


def ways(weights, slots):
    demand = Counter(slots)
    keys = list(demand)
    limit = tuple(demand.values())
    dp = Counter({(0,)*len(keys): 1})
    for w in weights:
        nxt = dp.copy()
        for state, count in dp.items():
            for i, k in enumerate(keys):
                if state[i] < limit[i] and w[k]:
                    z = list(state)
                    z[i] += 1
                    nxt[tuple(z)] += count*w[k]
        dp = nxt
    assert dp[limit] == partition_count(weights, slots)
    return dp[limit]


def geometry():
    for pool in pools():
        print("sides/sheets", sum(map(len,pool.values())), len(pool))
        for strict in (False,True):
            by = options(pool,strict)
            picked = {s:[r for r in group if r[0] in D] for s,group in pool.items()}
            obs = {s:signature(group,len(s) if strict else 0)
                   for s,group in picked.items() if group}
            assert len(obs) == 6
            fresh = [v for s,v in by.items() if s not in obs]
            print("match represented leaf count", strict, "outside sheets",len(fresh))
            for omit in [None]+list(obs):
                keep = [x for s,x in obs.items() if s!=omit]
                all_rows = [v for s,v in by.items() if s!=omit]
                fixed = [Counter([x]) for x in keep]
                print("omit", "-" if omit is None else "+".join(str(D.index(r[0])+1) for r in picked[omit]),
                      "whole,disjoint,broad", ways(fresh+fixed, keep),
                      ways(fresh,keep), ways(all_rows,keep))
            print("replace one original sheet", [ways(fresh,[x]) for x in obs.values()])


def toy():
    # Both orientations on one sheet, one ineligible same-leaf pair.
    p = {(1,2):[("a",1,"tv"),("b",1,"tr"),("c",2,"tv"),("d",2,"tr")],
         (3,4):[("e",3,"tv")], (5,6):[("f",5,"tv")]}
    weights = list(options(p,False).values())
    tv, pair = (0,("tv",)), (0,("tr","tv"))
    assert ways(weights,[pair]) == 2
    assert ways(weights,[tv,tv]) == 5
    assert ways(weights,[pair,tv,tv]) == 2
    assert ways(weights,[pair,pair]) == 0
    for n in range(4):
        for slots in product([tv,pair], repeat=n):
            brute = sum(Counter(x for x in assignment if x)==Counter(slots)
                        for assignment in product(*[[None]+list(w.elements()) for w in weights]))
            assert ways(weights,list(slots)) == brute


if __name__ == "__main__":
    toy()
    geometry()
