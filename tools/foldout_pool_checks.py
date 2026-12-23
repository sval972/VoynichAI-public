"""Read numeric E2381 summaries only. No old passage reader or chapter join."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
from math import log


def published():
    raw = Path("results/E2381/historical.json").read_bytes()
    assert sha256(raw).hexdigest() == "f7211be579710d034b2befe167a639901b9276efa6261155efb17f8d8301836e"
    rows = json.loads(raw)
    assert len(rows) == 70
    summary = Counter()
    for r in rows:
        assert set(r) == set("book pages shift stronger tied_including_pictured panel_scores recovered".split())
        assert r["book"] in ("2","3") and r["shift"] in range(7)
        assert len(r["pages"]) == 7 and all(type(i) is int for i in r.pop("pages"))
        x,y = r["stronger"], r["tied_including_pictured"]
        assert 0 <= x < 35 and 1 <= y <= 35-x
        points = r["panel_scores"]
        assert len(points)==3 and all(type(i) is int and i>=0 for i in points)
        assert r["recovered"] == (x==0 and y==1 and all(points))
        summary[r["book"],r["shift"]] += 1
    assert summary == Counter({(book,s):n for book,n in (("2",7),("3",3)) for s in range(7)})
    for shift in (False,True):
        part = [r for r in rows if bool(r["shift"])==shift]
        total = [sum(r["panel_scores"]) for r in part]
        ranks = [1+r["stronger"] for r in part]
        print("shifted",shift,"rows/recovered", len(part),sum(r["recovered"] for r in part),
              "assigned min/sum/max",min(total),sum(total),max(total),
              "optimistic rank min/max",min(ranks),max(ranks),
              "tied",sum(r["tied_including_pictured"]>1 for r in part))


def countermodel(parity):
    # 16 distinct tokens exclusive to donor 0, split according to subset parity.
    masks = [m for m in range(32) if m.bit_count()%2 == parity]
    assert len(masks)==16
    remedies = [{m for m in masks if m>>i&1} for i in range(7)]
    assert max(map(len,remedies))<=21
    layout = (0,1,2,1,1,0,1)
    matrices, unions = [], []
    for s in range(7):
        panels = [set().union(*(remedies[(i+s)%7] for i,j in enumerate(layout) if j==p))
                  for p in range(3)]
        matrices.append([[2*len(v) for v in panels]]+[[0]*3 for _ in range(6)])
        unions.append(2*len(set().union(*panels)))
    return matrices, unions


def confounds():
    # Fixed donor-only weights and document-set union. Terms are abstract integers.
    def score(pool, receiver, choice):
        freq = Counter(t for row in pool for t in set(row))
        matched = set(receiver) & set().union(*(pool[i] for i in choice))
        return sum(log(len(pool)/freq[t]) for t in sorted(matched))
    # One changing sheet. Also true against fully disjoint rivals.
    heading = [[0]*60]+[[] for _ in range(25)]
    identity = tuple(range(7))
    alts = [(i,)+identity[1:] for i in range(7,26)]
    assert all(score(heading,[0]*252,identity)>score(heading,[0],a) for a in alts)
    assert score(heading,[0],identity)==score(heading,[0]*252,identity[:-1]+(7,))
    # One topic-neutral style: donor i uses conventional variant i of the same formula.
    pool = [[i] for i in range(14)]
    all_sets = list(combinations(range(14),7))
    vals = [score(pool,identity,a) for a in all_sets]
    assert vals.count(max(vals))==1 and vals[0]==max(vals)
    assert all(score([[0]]*14,[0],a)==0 for a in all_sets)
    # An exact heading that every member uses still only needs one retained donor.
    repeated = [[0]]*7+[[]]*7
    assert sum(score(repeated,[0],a)>0 for a in all_sets)==len(all_sets)-1
    # Additions and removals across all seven slots in the same six-donor background.
    pool = [[0,1],[1,2],[2,3],[3,4],[4,5],[5,6],[6,7],[7,8]]
    for i in identity:
        six = tuple(j for j in identity if j != i)
        base = score(pool,range(9),six)
        unique = set(pool[i]).difference(*(pool[j] for j in six))
        direct = sum(log(len(pool)/sum(t in row for row in pool)) for t in unique)
        gain = score(pool,range(9),identity)-base
        assert abs(gain-direct)<1e-10
        replacement = six+(7,)
        assert abs(gain-(score(pool,range(9),replacement)-base)
                   -(score(pool,range(9),identity)-score(pool,range(9),replacement)))<1e-10
    assert score(repeated,[0],identity)==score(repeated,[0],identity[:-1])
    # Changed supplier widths alone move a token across the pooled boundary.
    layout = (0,1,2,1,1,0,1)
    sizes = [(42,21,84)[layout[-s % 7]] for s in range(7)]
    assert sum(n>=22 for n in sizes)==3 and sum(n>=43 for n in sizes)==1


if __name__ == "__main__":
    even,u = countermodel(0)
    odd,v = countermodel(1)
    assert even==odd and u==[30]*7 and v==[32]*7
    confounds()
    print("invented checks passed")
    published()
