"""Score the preregistered paired direction, with unknown visual classifications retained."""
from collections import Counter,defaultdict
from fractions import Fraction
from math import comb


def comparison(a,b):
    if a not in "FVU" or b not in "FVU" or len(a)!=1 or len(b)!=1:
        raise ValueError("Invalid flower rating")
    if "U" in (a,b):
        return "U"
    if a==b:
        return "T"
    return "W" if a=="F" else "L"


def sign_tail(w,n):
    if not 0<=w<=n:
        raise ValueError("Invalid paired counts")
    return Fraction(sum(comb(n,k) for k in range(w,n+1)),2**n)


def checks(rows,mode,optimistic=False):
    # Each element identifies a pair, its book/split, its quire and the scores.
    counts=Counter()
    by_scope=defaultdict(Counter)
    by_quire=defaultdict(Counter)
    seen=set()
    for name,scope,quire,a,b in rows:
        if name in seen:raise ValueError("Duplicate pair")
        seen.add(name)
        v=comparison(a,b)
        counts[v]+=1
        by_scope[scope][v]+=1
        by_quire[quire][v]+=1
    def wins(c):return c["W"]+(c["U"] if optimistic else 0)
    def losses(c):return c["L"]+(0 if optimistic else c["U"])
    n=counts["W"]+counts["L"]+counts["U"]
    fraction=sign_tail(wins(counts),n)
    approved=n>0 and counts["W"]+counts["L"]+(counts["U"] if optimistic else 0)>=7 and fraction<=Fraction(1,20)
    if mode=="known":
        if set(by_scope)!={"2","3"}:raise ValueError("Known matched books changed")
        approved &= all(wins(c)>0 for c in by_scope.values())
    elif mode=="native":
        if set(by_scope)!={"train","validation"}:raise ValueError("Missing development split")
        # A local lead must survive even if all undecided cases go the other way.
        approved &= all(wins(c)>losses(c) for c in by_scope.values())
        approved &= all(wins(counts)-wins(c)>losses(counts)-losses(c) for c in by_quire.values())
    else:
        raise ValueError("Unknown study stage")
    return dict(counts={k:counts[k] for k in "WLTU"},tail=[fraction.numerator,fraction.denominator],
                passed=bool(approved),by_scope={k:dict(c) for k,c in by_scope.items()},
                by_quire={k:dict(c) for k,c in by_quire.items()})


def manuscript_decision(rows):
    if checks(rows,"native")["passed"]:return "PICTURE ASSOCIATION SUPPORTED"
    if not checks(rows,"native",True)["passed"]:return "FROZEN STRONG ASSOCIATION UNSUPPORTED"
    return "UNRESOLVED"
