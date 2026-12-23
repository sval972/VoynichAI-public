"""Verify the reported integer numerator independently, using per-word backward scans."""
from collections import Counter


def verify(words,k,proof):
    assert type(k) is int and k>=0 and all(type(w) is bytes and w for w in words)
    p, den = proof['prices'],proof['scale']
    assert type(den) is int and den>0 and all(type(x) is int for x in p)
    assert len(p)==sum(map(len,words))
    pos = 0
    gain = Counter()
    for w in words:
        prices = p[pos:pos+len(w)]
        pos += len(w)
        # Equal-width copies, evaluated right to left. A jump skips to first compatible start.
        for size in range(1,len(w)+1):
            seen = {}
            for j in range(len(w)-size,-1,-1):
                t = w[j:j+size]
                shifts = seen.setdefault(t,{})
                take = sum(prices[j:j+size])-den
                s = w.find(t,j+size)
                r = w.find(t,j+1)
                shifts[j] = max(take+shifts.get(s,0),shifts.get(r,0))
            for t,d in seen.items():
                gain[t] += d[min(d)]
    penalty = sum(v for _,v in gain.most_common(k))
    raw = sum(p)-penalty
    assert raw==proof['numerator'] and proof['lower']==(raw+den-1)//den
    return proof['lower']


def tiling(words,k,cuts):
    assert len(words)==len(cuts) and len(set(t for row in cuts for t in row))<=k
    for w,row in zip(words,cuts):
        assert row and all(type(t) is bytes and t for t in row) and b''.join(row)==w
    return sum(map(len,cuts))


def relaxation(words,k,weights,den):
    # (type, mass numerator, tuple of (word ordinal, offset) pairs)
    assert type(den) is int and den>0
    coverage, mass = Counter(),Counter()
    uses=0
    for t,copies,slots in weights:
        assert t and slots and type(copies) is int and copies>0
        mass[t]+=copies
        touched=set()
        for j,i in slots:
            assert 0<=j<len(words) and i>=0 and words[j][i:i+len(t)]==t
            for p in range(i,i+len(t)):
                assert (j,p) not in touched
                touched.add((j,p))
                coverage[j,p]+=copies
            uses+=copies
    assert sum(mass.values())<=k*den and max(mass.values())<=den
    assert all(coverage[j,i]==den for j,w in enumerate(words) for i in range(len(w)))
    return uses
