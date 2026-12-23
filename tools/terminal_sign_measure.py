"""Pure E2387 scoring and deterministic comparison. No file or database access."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import lcm

SIGNS = [""] + sorted(set("abcdefghijklmnopqrstuvwxyz") | {"ckh","cth","cph","cfh","ch","sh"})
PANELS = 999


def support(stock, sheet, left, right):
    """Count other supporting parchment sheets separately for the two readings."""
    literal = len(stock.get(left+right,set()) - {sheet})
    deleted = len(stock.get(left[:-1]+right,set()) - {sheet}) if len(left)>1 else 0
    return literal,deleted


def wrong_index(panel,loc,count):
    """Uniform hash-to-index with rejection of the incomplete final residue block."""
    limit=2**256 - (2**256 % count)
    counter=0
    while True:
        value=int.from_bytes(sha256(f"E2387|{panel}|{loc}|{counter}".encode("ascii")).digest(),"big")
        if value<limit:
            return value%count
        counter+=1


def bounds(events,where):
    result={}
    for sign in SIGNS:
        c=Counter(total=0,literal=0,added=0,both=0,bearing=0,deletable=0,bearing_recovered=0,recovered=0)
        for loc in where:
            e=events[loc]
            a,b=e["actual"]
            bearing=bool(sign and e["end"]==sign)
            fits=bearing and b>0
            c["total"]+=1
            c["bearing"]+=bearing
            c["deletable"]+=bearing and e["removable"]
            c["literal"]+=a>0
            c["added"]+=not a and fits
            c["both"]+=a>0 and fits
            c["bearing_recovered"]+=bearing and bool(a or fits)
            c["recovered"]+=bool(a or fits)
        result[sign]=dict(c)
    best=max(v["recovered"] for v in result.values())
    return dict(by_sign=result,maximum=best,all_maximizers=[s for s in SIGNS if result[s]["recovered"]==best])


def incremental(pair):
    return int(pair[0]==0 and pair[1]>0)


def specificity(events,offers,draw_count=PANELS):
    """Exact common-sign differences with equal sheet weights; actual and null selection identical."""
    if not offers:
        return {"status":"unassessable"}
    loci=sorted(offers)
    sheets={loc:next(iter(events.values()))[loc]["sheet"] for loc in loci}
    counts=Counter(sheets.values())
    den=lcm(*(counts[sheets[k]]*len(offers[k]) for k in loci))
    weights={k:den//counts[sheets[k]] for k in loci}
    sheetsums={w:defaultdict(Counter) for w in events}
    actual={w:Counter() for w in events}
    prepared=[]
    for loc in loci:
        m=len(offers[loc])
        per_view={}
        for w in events:
            e=events[w][loc]
            assert e["sheet"]==sheets[loc]
            xs=[incremental(e["wrong"][str(n)]) for n in offers[loc]]
            base=sum(xs)*(weights[loc]//m)
            gain=weights[loc]*incremental(e["actual"])-base
            sign=e["end"]
            actual[w][sign]+=gain
            sheetsums[w][sheets[loc]][sign]+=gain
            per_view[w]=(sign,[weights[loc]*v-base for v in xs])
        prepared.append((loc,m,per_view))
    def select(totals):
        scores={s:min(totals[w][s] for w in events) for s in SIGNS}
        best=max(scores.values())
        return best,[s for s in SIGNS if scores[s]==best]
    peak,winners=select(actual)
    chosen=winners[0]
    null=[]
    for panel in range(draw_count):
        totals={w:Counter() for w in events}
        for loc,m,views in prepared:
            k=wrong_index(panel,loc,m)
            for w,(sign,values) in views.items():
                totals[w][sign]+=values[k]
        null.append(select(totals)[0])
    denom=den*len(counts)
    def frac(a,b):
        return str(Fraction(a,b))
    omit={h:{w:frac(actual[w][chosen]-sheetsums[w][h][chosen],den*(len(counts)-1))
             for w in events} for h in counts} if len(counts)>1 else {}
    cutoff=sorted(null)[(95*draw_count+99)//100-1]
    return dict(denominator=denom,sign_gains={w:{s:frac(actual[w][s],denom) for s in SIGNS} for w in events},
                sheet_n=dict(counts),joint=frac(peak,denom),maximizers=winners,chosen=chosen,
                null_n=draw_count,null_at_or_above=sum(x>=peak for x in null),null_equal=null.count(peak),
                null_95=frac(cutoff,denom),null_histogram=dict(Counter(null)),omissions=omit,
                positive=bool(peak>0 and peak>cutoff and omit and all(Fraction(x)>0 for r in omit.values() for x in r.values())))
