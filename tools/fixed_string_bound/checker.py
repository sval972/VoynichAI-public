"""Independent verification on private in-memory material. No imports from producer."""
from fractions import Fraction
from itertools import chain
from math import gcd


def rational(rows, n):
    # Test full rank cheaply with a proven prime, never use modular failure as deficiency.
    def reduce(p):
        echelon = {}
        for row in rows:
            a = [v%p for v in row] if p else list(row)
            while any(a):
                i = next(j for j,v in enumerate(a) if v)
                if i not in echelon:
                    factor = pow(a[i],-1,p) if p else Fraction(1,a[i])
                    echelon[i] = [v*factor%p if p else v*factor for v in a]
                    break
                a = [(u-a[i]*v)%p if p else u-a[i]*v for u,v in zip(a,echelon[i])]
            if len(echelon)==n:
                return n
        return len(echelon)
    if n==0 or not rows:
        return 0
    # Remove only exact column redundancies. A fixed two-sign emission can
    # leave two identical columns in almost every reduced sample.
    unique = tuple(dict.fromkeys(col for col in zip(*rows,strict=True) if any(col)))
    if not unique:
        return 0
    if len(unique)<n:
        rows = tuple(zip(*unique,strict=True))
        n = len(unique)
    return n if reduce(65537)==n else reduce(None)


def check_pack(contexts, proposed):
    # Distinct vertex objects for missing edges on the left and right.
    g = {}
    for a,b in contexts:
        l = ('L',a) if a else ('l',b)
        r = ('R',b) if b else ('r',a)
        g[a,b] = (l,r)
    assert len(proposed)==len(set(proposed)) and set(proposed)<=set(contexts)
    matched = {g[e] for e in proposed}
    assert len(set(chain.from_iterable(matched)))==2*len(proposed)
    # Construct a vertex cover of equal size by alternating reachability.
    left = {l for l,r in g.values()}
    reach = left-{l for l,r in matched}
    while True:
        prev = len(reach)
        reach.update({r for l,r in g.values() if l in reach and (l,r) not in matched})
        reach.update({l for l,r in matched if r in reach})
        if prev==len(reach):
            break
    cover = (left-reach) | (reach-left)
    assert len(cover)==len(proposed)
    assert all(a in cover or b in cover for a,b in g.values())


def factorable(s, basis):
    valid = [False]*len(s)+[True]
    for i in reversed(range(len(s))):
        valid[i] = any(s[i:i+len(u)]==u and valid[i+len(u)] for u in basis)
    return valid[0]


def one_possible(words, x, letters):
    # No length bound. A sole x-bearing word is a substring of the shortest
    # word containing x. Test every such compound, retaining all other literals.
    s = min((w for w in words if x in w),key=len)
    for i in range(len(s)):
        for j in range(i+2,len(s)+1):
            u = s[i:j]
            if x in u and all(factorable(w,(set(letters)-{x})|{u}) for w in words if x in w):
                return True
    return False


def verify(items, b, result, getrank=rational):
    words = sorted(set(items))
    letters = sorted(set(chain.from_iterable(words)))
    n = len(letters)
    assert b>=n and all(isinstance(w,str) and w for w in words)
    assert (result['n'],result['budget'])==(n,b)
    if not words:
        assert result==dict(n=0,budget=b,rank=0,lower=0,upper=0,state='vacuous',proof={},
                            witness=None,powers=None)
        return
    vectors = set()
    for w in words:
        row = [0]*n
        for c in w:
            row[letters.index(c)]+=1
        vectors.add(tuple(row))
    vectors = tuple(sorted(vectors,key=lambda v:(sum(v),v)))
    rank = getrank(vectors,n)
    assert result['rank']==rank and set(result['proof'])==set(letters)
    forced = set()
    rzero = []
    for col,x in enumerate(letters):
        p = result['proof'][x]
        zeros = tuple(row[:col]+row[col+1:] for row in vectors if not row[col])
        z = getrank(zeros,n-1)
        rzero.append(z)
        assert z==p['r0']
        if x in words:
            assert p==dict(r0=z,reason='literal',packs=None,compound=None)
            forced.add(x)
            continue
        edges = [set() for _ in range(3)]
        for w in words:
            pos = [j for j in range(len(w)) if w[j]==x]
            if pos:
                for k,j in enumerate((pos[0],pos[0],pos[-1])):
                    if k or len(pos)==1:
                        edges[k].add((w[j-1:j] or None,w[j+1:j+2] or None))
        for g,m in zip(edges,p['packs'],strict=True):
            check_pack(g,m)
        high = max(len(m) for m in p['packs'])
        if p['compound']:
            t = p['compound']
            assert x in t and len(t)>1
            assert all(factorable(w,(set(letters)-{x})|{t}) for w in words if x in w)
        elif z+1==b and z+high<=b:
            assert not one_possible(words,x,letters)
        reason = ('packing' if z+high>b else
                  'one' if z+1==b and p['compound'] is None else None)
        if reason:
            forced.add(x)
            assert p['compound'] is None
        assert p['reason']==reason
    if b==n and min(rzero)==n-1:
        run_gcd = {}
        for x in letters:
            lens = [len(y) for w in words for y in ''.join(c if c==x else ' ' for c in w).split()]
            run_gcd[x] = gcd(*lens)
        assert result['powers']==run_gcd
        assert forced=={c for c in letters if run_gcd[c]==1}
    else:
        assert result['powers'] is None
    proj = tuple(tuple(r[i] for i,x in enumerate(letters) if x not in forced) for r in vectors)
    lower = max(rank,len(forced)+getrank(proj,n-len(forced)),1+max(rzero),
                len(set(s[:1] for s in words)),len(set(s[-1:] for s in words)))
    witness = result['witness']
    upper = n
    if witness is not None:
        code,parses = witness
        assert 0<len(code)==len(set(code))<=b and set(code)==set(chain.from_iterable(parses))
        assert all(code) and any(len(t)>1 for t in code)
        assert forced<=set(code)
        assert all(''.join(path)==w for w,path in zip(words,parses,strict=True))
        upper = min(n,len(code))
        state = 'compound'
    elif forced==set(letters) and (b==n or all(len(w)==1 for w in words)):
        state = 'literal'
    else:
        state = 'unresolved'
    assert (result['lower'],result['upper'],result['state'])==(lower,upper,state)
    assert lower<=upper
