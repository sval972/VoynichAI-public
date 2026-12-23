"""E2375 r02 rules. Only the caller has access to any manuscript data."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import groupby
from math import comb, factorial, prod


def _allocations(columns, size):
    """Distribute one distinguishable row type and count orders within its positions."""
    def visit(i, remaining, prefix, weight):
        if i == len(columns):
            if remaining == 0:
                yield tuple(sorted(prefix)), weight
            return
        cap, history = columns[i]
        for used in range(min(cap,remaining)+1):
            yield from visit(i+1, remaining-used, prefix+[(cap-used,history+(used,))],
                             weight*comb(remaining,used))
    yield from visit(0,size,[],1)


def _maximum(columns):
    # Every residual token is a different singleton left row. One can score per such column.
    opts = {0:0}
    for cap, history in columns:
        new = {}
        for mask,score in opts.items():
            new[mask] = max(new.get(mask,0),score+int(cap>0))
            for i,weight in enumerate(history):
                if weight and not mask & (1<<i):
                    both = mask | (1<<i)
                    new[both] = max(new.get(both,0),score+weight)
        opts = new
    return max(opts.values())


@lru_cache(None)
def histogram(left, right, tail_zero, tail_one):
    """Exact conditional M histogram and joint H/M/tail count, without observed pair order."""
    n = sum(left)
    if n != sum(right) or n>16 or min((*left,*right))<1:
        raise ValueError("Unexpected margin geometry")
    repeated = [v for v in left if v>1]
    singles = left.count(1)
    denominator = factorial(n)//prod(factorial(v) for v in right)
    states = {tuple(sorted((v,()) for v in right)):1}
    for size in repeated:
        following = defaultdict(int)
        for columns,weight in states.items():
            for new,ways in _allocations(columns,size):
                following[new] += weight*ways
        states = following
    distribution = Counter()
    joint = 0
    for columns,weight in states.items():
        arrangements = weight*factorial(singles)//prod(factorial(v) for v,_ in columns)
        best = _maximum(columns)
        distribution[best] += arrangements
        if best<n-1 or n-len(left)<5:
            continue
        mixed = [(s,[vec[i] for _,vec in columns]) for i,s in enumerate(repeated)
                 if max(vec[i] for _,vec in columns)<s]
        if not mixed and 40*tail_zero<=denominator:
            joint += arrangements
        if len(mixed)==1 and 40*tail_one<=denominator:
            size,row = mixed[0]
            numerator = arrangements*sum(v for v in row if size-v==1)
            if numerator%size:
                raise ArithmeticError("Noninteger first-position count")
            joint += numerator//size
    if sum(distribution.values())!=denominator:
        raise ArithmeticError("M histogram did not normalize")
    return dict(histogram={str(m):v for m,v in sorted(distribution.items())},
                denominator=denominator,joint=joint,ceiling=max(distribution))


def diagnostics(left, right, get_tail):
    paired = [(a,b) for a,b in zip(left,right,strict=True) if a is not None and b is not None]
    x,y = zip(*paired)
    lc,rc = [tuple(sorted(Counter(v).values())) for v in (x,y)]
    opportunity = histogram(lc,rc,get_tail(lc,rc,0),get_tail(lc,rc,1))
    runs = [sum(1 for _ in groupby(v)) for v in (x,y)]
    return dict(opening_margin=list(lc),closing_margin=list(rc),runs=runs,
                interleaved=runs[0]-len(lc),opportunity=opportunity)


def validate_geometry(left, right, context_left, context_right):
    if (len(left),len(right),len(context_left),len(context_right))!=(16,16,15,15):
        raise ValueError("Physical row windows changed")
    if [i for i,s in enumerate(left,1) if s is None]!=[8,10,15] or None in right:
        raise ValueError("P3 per-end masks changed")
    if sorted(Counter(a for a in left if a is not None).values())!=[1,2,2,4,4]:
        raise ValueError("P3 opening margin changed")
    if sorted(Counter(b for a,b in zip(left,right) if a is not None).values())!=[2,2,4,5]:
        raise ValueError("P3 aligned-forward closing margin changed")
    for column in (context_right,context_right[::-1]):
        valid = [a for a,b in zip(context_left,column) if a is not None and b is not None]
        if (len(valid),len(valid)-len(set(valid)))!=(13,6):
            raise ValueError("P1 comparison geometry changed")


def final_decision(primary, context, details, context_details):
    aligned = primary["0"]
    winning = [name for name,v in aligned.items() if v["qualifies"]]
    displaced = [v for offset in ("-1","1") for v in primary[offset].values()]
    if all(v["best"]+16-v["n"]<13 for v in [*aligned.values(),*displaced]):
        return "NEAR-EXACT PAIRED EDGES EXCLUDED AT TESTED OFFSETS"
    if (len(winning)==1 and details["0"][winning[0]]["interleaved"]>=5
            and not any(v["qualifies"] for v in [*displaced,*context.values()])
            and any(s["opportunity"]["joint"]>0 for s in context_details.values())):
        return "ORDERED ECHO SUPPORTED ON THIS BLOCK"
    return "UNRESOLVED"
