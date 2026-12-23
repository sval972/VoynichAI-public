"""Necessary conditions for a consecutive positional counter hidden in shuffled captions."""
from collections import Counter
from functools import lru_cache
from itertools import product


@lru_cache(maxsize=None)
def capacities(n, base, audit):
    q, r = divmod(n, base)
    slots = [q+1]*r + [q]*(base-r)
    high_groups = 1+(n-1+base-1)//base
    if audit:
        quotients = []
        for begin in range(base):
            interval = range(begin, begin+n)
            counts = Counter(x%base for x in interval)
            assert sorted((counts[k] for k in range(base)),reverse=True)==slots
            quotients.append(len({x//base for x in interval}))
        assert max(quotients)==high_groups
    return slots, high_groups


def coverage(words, suffix, width, reverse):
    cells = []
    for word in words:
        text = word[::-1] if reverse else word
        if not text.endswith(suffix) or len(text)<len(suffix)+width:
            continue
        stop = len(text)-len(suffix)
        cells.append((text[:stop-width],text[stop-width:stop]))
    return cells


def bound(words, n, audit):
    assert 0 <= len(words) <= n and all(words)
    best = {k:(len(words),None) for k in ("joint","low_only","carry_only")}
    for reverse in (False,True):
        oriented = [s[::-1] if reverse else s for s in words]
        suffixes = {""} | {w[-j:] for w in oriented for j in range(1,len(w))}
        for suffix in sorted(suffixes):
            longest = max((len(w)-len(suffix) for w in oriented if w.endswith(suffix)), default=0)
            for width in range(1,longest+1):
                pairs = coverage(words,suffix,width,reverse)
                highs = sorted(Counter(h for h,_ in pairs).values(),reverse=True)
                lows = sorted(Counter(d for _,d in pairs).values(),reverse=True)
                for base in range(2,n+1):
                    slots, allowed_roots = capacities(n, base, audit)
                    low_match = sum(min(a,b) for a,b in zip(lows,slots))
                    high_match = sum(highs[:allowed_roots])
                    if audit:
                        q,r = divmod(n,base)
                        # Grant the high-frequency digit slots to the most frequent observed forms.
                        low_oracle = sum(min(c,q) for c in lows[:base])+min(r,sum(c>q for c in lows[:base]))
                        assert low_oracle==low_match
                        assert sum(max(0,c) for c in highs[allowed_roots:])+high_match==len(pairs)
                    for k, kept in (("joint",min(low_match,high_match)),("low_only",low_match),
                                    ("carry_only",high_match)):
                        missed = len(words)-kept
                        if best[k][1] is None or missed < best[k][0]:
                            best[k] = (missed,dict(reverse=reverse,terminal=suffix,width=width,base=base,
                                                  layout_usable=len(pairs),low_capacity=low_match,
                                                  high_capacity=high_match))
    return {k:dict(floor=m,example=choice) for k,(m,choice) in best.items()}


def assess(pages, roster, audit):
    results = {}
    for mode, single in product(("roster","up_to_30"),(False,True)):
        data = {}
        counts = Counter()
        per_group = Counter()
        for page,labeled in pages.items():
            words = ["".join(ws) for _,ws in labeled if not single or len(ws)==1]
            n = roster[page] if mode=="roster" else 30
            fit = bound(words,n,audit)
            data[page] = dict(captions=len(words),slots=n,fit=fit)
            counts.update({k:r["floor"] for k,r in fit.items()})
            per_group[page[:3]] += fit["joint"]["floor"]
        results[mode+("_single" if single else "_joined")] = dict(
            pages=data,observed=sum(r["captions"] for r in data.values()),floor=dict(counts),
            group_floor=dict(per_group))
    return results
