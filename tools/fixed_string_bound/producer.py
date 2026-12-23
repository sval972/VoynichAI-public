"""Exact necessary conditions for a finite set of nonempty, word-bounded strings.
Pure functions. No external input, lookup, export or data connector.
"""
from collections import Counter, defaultdict
from math import gcd
from itertools import groupby


def rank(rows, width):
    """Integer row operations over Q. Return indices of an independent basis."""
    basis = {}
    keep = []
    for i, r in enumerate(rows):
        if len(basis) == width:
            break
        a = list(r)
        for p in range(width):
            if a[p] == 0:
                continue
            if p not in basis:
                basis[p] = a
                keep.append(i)
                break
            b = basis[p]
            f, g = a[p], b[p]
            d = gcd(f,g)
            f, g = f//d, g//d
            for j in range(p,width):
                a[j] = a[j]*g - b[j]*f
            d = gcd(*a)
            if d > 1:
                a = [v//d for v in a]
    return tuple(keep)


def neighborhood(word, i):
    return (word[i-1] if i else None, word[i+1] if i+1<len(word) else None)


def pack(edges):
    """Primal matching. Null on one side gets an endpoint private to this edge."""
    graph = defaultdict(dict)
    for e,(u,v) in enumerate(sorted(set(edges),key=lambda z:(z[0] or '',z[1] or ''))):
        assert u or v
        graph[(u,e if u is None else -1)][(v,e if v is None else -1)] = (u,v)
    match = {}
    def add(left,seen):
        for right in graph[left]:
            if right in seen:
                continue
            seen.add(right)
            if right not in match or add(match[right],seen):
                match[right] = left
                return True
        return False
    for left in graph:
        add(left,set())
    return tuple(graph[left][right] for right,left in match.items())


def one_bearing(words, x):
    """Find a usable compound with all other signs literal, else return None."""
    common_left = common_right = True
    before = after = None
    occurs = []
    g = 0
    for w in words:
        positions = [i for i,c in enumerate(w) if c == x]
        if not positions:
            continue
        occurs.append((w,positions))
        g = gcd(g,len(positions))
        for i in positions:
            l,r = neighborhood(w,i)
            if not l or l==x or (before and before!=l):
                common_left = False
            if not r or r==x or (after and after!=r):
                common_right = False
            before, after = l,r
    assert occurs
    if common_left:
        return before+x
    if common_right:
        return x+after
    for m in range(2,g+1):
        if g%m:
            continue
        cores = {w[z[j]:z[j+m-1]+1] for w,z in occurs for j in range(0,len(z),m)}
        if len(cores)==1:
            return cores.pop()
    return None


def segment(word, code):
    prev = {0:None}
    for pos in range(len(word)):
        if pos in prev:
            for s in code:
                if word.startswith(s,pos):
                    prev.setdefault(pos+len(s),(pos,s))
    i = len(word)
    if i not in prev:
        return None
    pieces = []
    while i:
        i,s = prev[i]
        pieces.append(s)
    return tuple(reversed(pieces))


def build(words, offered):
    order = sorted(offered,key=lambda s:(-len(s),s))
    paths = tuple(segment(w, order) for w in words)
    assert all(paths)
    used = tuple(sorted(set(t for p in paths for t in p)))
    assert any(len(t)>1 for t in used)
    return used, paths


def suffix_closure(words):
    """Only licensed if the output dictionary is prefix-free."""
    v = set(words)
    while True:
        old = len(v)
        for w in tuple(v):
            v.update(w[i:] for i in range(1,len(w)) if w[:i] in v)
        if len(v)==old:
            return tuple(sorted(v))


def power_options(words):
    g = defaultdict(int)
    for w in words:
        for c,run in groupby(w):
            g[c] = gcd(g[c],sum(1 for _ in run))
    return dict(g)


def evidence(words, alphabet, counts, x, b, base):
    i = alphabet.index(x)
    free = tuple(r for r in counts if not r[i])
    zero = base(free,len(alphabet)-1)
    if x in words:
        return dict(r0=zero,reason='literal',packs=None,compound=None)
    once,first,last = set(),set(),set()
    with_x = []
    for w in words:
        j = w.find(x)
        if j<0:
            continue
        with_x.append(w)
        k = w.rfind(x)
        if j==k:
            once.add(neighborhood(w,j))
        first.add(neighborhood(w,j))
        last.add(neighborhood(w,k))
    packs = tuple(pack(g) for g in (once,first,last))
    p = max(map(len,packs))
    reason = None
    candidate = one_bearing(with_x,x)
    if zero+p>b:
        reason = 'packing'
    elif zero+1==b and candidate is None:
        reason = 'one'
    if reason:
        assert candidate is None
    return dict(r0=zero,reason=reason,packs=packs,compound=candidate)


def rank_value(rows, dimension):
    return len(rank(rows,len(rows[0]))) if rows else 0


def inspect(vocabulary, budget=None, base=rank_value):
    """Budget at least observed alphabet size. Return PRIVATE proof material."""
    words = tuple(sorted(set(vocabulary)))
    if any(not isinstance(w,str) or not w for w in words):
        raise ValueError('invalid word')
    letters = tuple(sorted(set(''.join(words))))
    n = len(letters)
    b = n if budget is None else budget
    if type(b) is not int or b<n:
        raise ValueError('budget below local alphabet')
    if not words:
        return dict(n=0,budget=b,rank=0,lower=0,upper=0,state='vacuous',proof={},
                    witness=None,powers=None)
    counts = tuple(sorted({tuple(w.count(x) for x in letters) for w in words},key=lambda r:(sum(r),r)))
    r = base(counts,n)
    proofs = {x:evidence(words,letters,counts,x,b,base) for x in letters}
    forced = {x for x,t in proofs.items() if t['reason']}
    cols = [i for i,c in enumerate(letters) if c not in forced]
    projected = tuple(tuple(row[i] for i in cols) for row in counts)
    lower = max(r,len(forced)+base(projected,len(cols)),len({w[0] for w in words}),
                len({w[-1] for w in words}),max(p['r0'] for p in proofs.values())+1)
    options = power_options(words) if b==n and all(t['r0']==n-1 for t in proofs.values()) else None
    if options is not None:
        assert forced == {x for x,v in options.items() if v==1}
    possible = [(x,v['compound']) for x,v in proofs.items() if v['compound']]
    witness = None
    if possible:
        x,s = possible[0]
        witness = build(words,(set(letters)-{x})|{s})
    elif b>n and any(len(w)>1 for w in words):
        s = next(w[:2] for w in words if len(w)>1)
        witness = build(words,set(letters)|{s})
    upper = n if witness is None else min(n,len(witness[0]))
    assert lower<=upper
    if witness:
        state = 'compound'
    elif len(forced)==n:
        assert b==n or all(len(w)==1 for w in words)
        state = 'literal'
    else:
        state = 'unresolved'
    return dict(n=n,budget=b,rank=r,lower=lower,upper=upper,state=state,
                proof=proofs,witness=witness,powers=options)


def classify(result, k):
    if result['state']=='vacuous':
        return 'vacuous'
    if result['lower']>k:
        return 'excluded'
    if result['upper']<=k:
        return 'covered'
    return 'unresolved'
