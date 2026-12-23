"""Count within-ring witness agreement. No cross-ring positions leave the intake."""
from collections import Counter
from fractions import Fraction
import json
import re
import sqlite3

from tools.f49_tally import DATABASE, MANIFEST
from tools.second_sign_opportunity import UNIT


def distances(left, right):
    """Minimum unit edit cost and path multiplicities on every prefix pair."""
    rows, cols = len(left) + 1, len(right) + 1
    costs = [[0] * cols for _ in range(rows)]
    counts = [[1] * cols for _ in range(rows)]
    costs[0] = list(range(cols))
    for i in range(1, rows):
        costs[i][0] = i
        for j in range(1, cols):
            steps = [(costs[i-1][j] + 1, counts[i-1][j]),
                     (costs[i][j-1] + 1, counts[i][j-1]),
                     (costs[i-1][j-1] + (left[i-1] != right[j-1]), counts[i-1][j-1])]
            best = min(d for d, _ in steps)
            costs[i][j] = best
            counts[i][j] = sum(n for d, n in steps if d == best)
    return costs, counts


def compulsory_diagonals(left, right):
    prefix, first = distances(left, right)
    suffix, last = distances(left[::-1], right[::-1])
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            a, b = len(left)-i-1, len(right)-j-1
            if (prefix[i][j] + (x!=y) + suffix[a][b] == prefix[-1][-1]
                    and first[i][j] * last[a][b] == first[-1][-1]):
                yield i, j


def compulsory_matches(left, right):
    return ((i,j) for i,j in compulsory_diagonals(left,right) if left[i] == right[j])


def isolated(record, pos):
    # Ring endpoints share a physical join with no IVTFF internal boundary tag.
    boundaries = record["boundaries"]
    return (0 < pos < len(record["segments"])-1 and
            boundaries[pos-1] == boundaries[pos] == "certain")


def occupied_quarters(positions):
    """Range for equal-token spacing over every possible quarter-boundary origin."""
    if not positions:
        return [0,0]
    breaks = sorted({(4*p) % 1 for p in positions})
    offsets = [(a+b)/2 for a,b in zip(breaks,breaks[1:]+[breaks[0]+1])]
    counts = [len({int((4*p-shift) % 4) for p in positions}) for shift in offsets]
    return [min(counts),max(counts)]


def within_ring(records, stock=None):
    a, b = records
    left, right = a["segments"], b["segments"]
    eligible = {x for x in left if UNIT.fullmatch(x) and left.count(x) == right.count(x) == 4}
    if stock is None:
        stock = eligible
    upper = (Counter(left) & Counter(right))
    accepted = Counter()
    positions = [[],[]]
    for i, j in compulsory_matches(left, right):
        if left[i] in stock and isolated(a, i) and isolated(b, j):
            accepted[left[i]] += 1
            positions[0].append(Fraction(2*i+1,2*len(left)))
            positions[1].append(Fraction(2*j+1,2*len(right)))
    return stock, dict(lengths=[len(left),len(right)], upper=sum(upper[x] for x in stock),
                       compulsory_isolated=sum(accepted.values()), distinct=len(accepted),
                       type_multiplicities=sorted(accepted.values()),
                       ordinal_quarters=[occupied_quarters(p) for p in positions])


def reference_neighborhoods(records, stock):
    """Return names only; the enrollment step never receives index angles or positions."""
    it,zl = records
    a,b = it["segments"],zl["segments"]
    if len(b) != 68:
        raise ValueError("Expected four 17-station ZL copies")
    for seq in (a,b):
        named = [s for s in seq if s in stock]
        if len(named)!=24 or len(set(named[:6]))!=6 or named!=named[:6]*4:
            raise ValueError("Six phase markers fail cyclic index check")
    forced = {j:i for i,j in compulsory_diagonals(a,b) if isolated(it,i) and isolated(zl,j)}
    same = {j for j,i in forced.items() if a[i]==b[j]}
    phases = {k:range(k,68,17) for k in range(17)}
    targets = {k:b[k] for k,slots in phases.items() if set(slots)<=same and
               b[k] in stock and all(b[j]==b[k] for j in slots)}
    local = {}
    for mode in ("same type","same reading","same position"):
        anchors = set()
        for k, slots in phases.items():
            if any(b[j] in stock for j in slots) or not set(slots)<=forced.keys():
                continue
            if mode!="same position" and not set(slots)<=same:
                continue
            if mode=="same type" and len({b[j] for j in slots})!=1:
                continue
            anchors.add(k)
        if not anchors:
            raise ValueError("No homologous local anchors")
        spans = {v:max(min((k-h)%17 for h in anchors),min((h-k)%17 for h in anchors))
                 for k,v in targets.items()}
        local[mode]=(len(anchors),{d:{v for v,s in spans.items() if s<=d} for d in (1,2,3,4,8)})
    return local


def localizable_counts(records, roster):
    """Shortest common plain-text locator unique around each *single* ring."""
    a,b = records
    left,right = a["segments"],b["segments"]
    widths = Counter()
    for i,j in compulsory_matches(left,right):
        if left[i] not in roster or not isolated(a,i) or not isolated(b,j):
            continue
        best = None
        for width in range(1,6):
            for start in range(width):
                if i-start<0 or j-start<0:
                    continue
                x,y = left[i-start:i-start+width],right[j-start:j-start+width]
                if len(x)!=width or x!=y or not all(re.fullmatch("[a-z]+",s) for s in x):
                    continue
                if any(not isolated(rec,k) for rec,pos in ((a,i),(b,j))
                       for k in range(pos-start,pos-start+width)):
                    continue
                if all(sum((seq+seq)[s:s+width]==x for s in range(len(seq)))==1
                       for seq in (left,right)):
                    best = width
                    break
            if best is not None:
                break
        widths[best or 0] += 1
    return dict(sorted(widths.items()))


def main():
    group = json.loads(MANIFEST.read_bytes())["f57"]
    if group["split"] != "validation" or "f57v" not in group["pages"]:
        raise ValueError("Development release mismatch")
    query = """SELECT source_id,record_json FROM loci WHERE folio_group='f57' AND
        split='validation' AND page='f57v' AND locus_type='Cc' AND source_id IN ('IT','ZL')
        AND json_extract(record_json,'$.locus_number')=? ORDER BY source_id"""
    stock = None
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        for locus in (3,2,4,5):
            rows = db.execute(query,(locus,)).fetchall()
            if [w for w, _ in rows] != ["IT","ZL"]:
                raise ValueError("Witness intake mismatch")
            records = [json.loads(r) for _,r in rows]
            stock, result = within_ring(records, stock)
            print("R"+str(locus-1), result)
            if locus==3:
                neighborhoods = reference_neighborhoods(records,stock)
            else:
                for mode,(n,levels) in neighborhoods.items():
                    print(mode,n,"anchors; counts at spans 1/2/3/4/8",
                          [within_ring(records,roster)[1]["compulsory_isolated"] for roster in levels.values()])
                print("Unique within-ring locator lengths",localizable_counts(records,neighborhoods["same position"][1][3]))


if __name__ == "__main__":
    main()
