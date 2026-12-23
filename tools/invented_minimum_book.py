"""Inventions only. Standalone minimum dictionary certificates, no input paths."""
from fractions import Fraction
from itertools import combinations, product
from time import process_time

class Limit(Exception):
    pass


def meter(words, limit):
    if len(words)>60 or len(set(''.join(words)))>10 or max(map(len,words),default=0)>12:
        raise Limit
    def tick():
        nonlocal limit
        limit -= 1
        if limit<0:
            raise Limit
    return tick


def plan(W,t):
    # Use as many t-resistant charges as possible.
    R = set(''.join(W))
    order = []
    while R:
        for x in sorted(R):
            rows = tuple(w for w in W if R.intersection(w)=={x})
            if len(rows)>t:
                order.append((x,rows[:t+1]))
                R.remove(x)
                break
        else:
            break
    groups = []
    while R:
        S = {min(R)}
        while True:
            V = tuple(w for w in W if S.intersection(w))
            expanded = R.intersection(''.join(V))
            if expanded == S:
                break
            S = expanded
        groups.append((frozenset(S),V))
        R -= S
    return order,groups


def attempt(S,V,k,t,tick):
    """Find reduced book missing <=t types or prove none. First new piece branching."""
    dead = {}
    def search(D):
        tick()
        if D in dead:
            return None
        bad = []
        for w in V:
            reach = {0}
            add = set()
            for i in range(len(w)):
                if i not in reach:
                    continue
                if w[i] not in S:
                    reach.add(i+1)
                else:
                    for j in range(i+1,len(w)+1):
                        if w[j-1] not in S:
                            continue
                        u = w[i:j]
                        if u in D:
                            reach.add(j)
                        elif len(D)<k:
                            add.add(u)
            if len(w) not in reach:
                bad.append((len(add),len(w),w,add))
        if len(bad)<=t:
            return D
        cut = sorted(bad)[:t+1]
        for piece in sorted(set().union(*(b[3] for b in cut)),key=lambda u:(len(u),u)):
            result = search(D|{piece})
            if result is not None:
                return result
        dead[D] = tuple(b[2] for b in cut)
        return None
    return search(frozenset()), dead


def replay(S,V,k,t,dead,tick):
    """Independently enumerate all cuts, not a reachable-prefix calculation."""
    if k<0:
        assert not dead
        return
    pending = [frozenset()]
    seen = set()
    while pending:
        D = pending.pop()
        if D in seen:
            continue
        seen.add(D)
        assert len(D)<=k
        bad = dead[D]
        assert len(set(bad))==len(bad)==t+1 and set(bad)<=set(V)
        for w in bad:
            for mask in range(1<<(len(w)-1)):
                tick()
                start = 0
                for end in range(1,len(w)+1):
                    if end<len(w) and not mask & (1<<(end-1)):
                        continue
                    u = w[start:end]
                    start = end
                    if len(u)==1 and u not in S:
                        continue
                    if u[0] not in S or u[-1] not in S:
                        break
                    if u not in D:
                        if len(D)<k:
                            pending.append(D|{u})
                        break
                else:
                    raise AssertionError("claimed miss already covered")
    assert seen==set(dead)


def certify(words,t,result,limit=1_000_000):
    W = sorted(set(words))
    tick = meter(W,limit)
    lb,order,parts,parses = result
    R = set(''.join(W))
    for x,rows in order:
        assert x in R and len(set(rows))==t+1 and set(rows)<=set(W)
        assert all(set(w)&R=={x} for w in rows)
        R.remove(x)
    assert set().union(*(s for s,_,_ in parts))==R
    assert sum(len(s) for s,_,_ in parts)==len(R)
    for s,b,dead in parts:
        V = [w for w in W if set(w)&s]
        assert s and all((set(w)&R)<=s for w in V) and 0<=b<=len(s)
        replay(s,V,b-1,t,dead,tick)
    assert lb==len(order)+sum(b for s,b,_ in parts)
    assert tuple(w for w,_ in parses)==tuple(words)
    assert all(all(p) and ''.join(p)==w for w,p in parses)
    book = {u for _,p in parses for u in p}
    assert lb<=len(book)<=len(set(''.join(W)))
    assert t or len(book)==lb


def solve(words,t=0,limit=1_000_000,whole=False):
    """t=0 exact. t>0 gives certified lower and a full-coverage upper book."""
    assert all(words) and t>=0
    W = sorted(set(words))
    try:
        tick = meter(W,limit)
        order,groups = plan(W,t)
        if whole and W:
            order,groups = [],[(frozenset(''.join(W)),W)]
        parts = []
        book = {x for x,_ in order}
        for S,V in groups:
            dead = {}
            for k in range(len(S)+1):
                found,fail = attempt(S,V,k,t,tick)
                if found is not None:
                    break
                dead = fail
            assert found is not None
            parts.append((S,k,dead))
            book.update(found)
        lb = len(order)+sum(b for _,b,_ in parts)
        if t:
            book = set(''.join(W))   # full coverage, no claim of upper tightness
        parses = []
        for w in words:
            paths = {len(w):()}
            for i in reversed(range(len(w))):
                for j in range(i+1,len(w)+1):
                    if j in paths and w[i:j] in book:
                        paths[i] = (w[i:j],)+paths[j]
                        break
            parses.append((w,paths[0]))
        result = lb,order,parts,parses
        certify(words,t,result,limit)
        return result
    except Limit:
        return None  # unresolved, never credit an unfinished bound


def oracle(W,stats):
    """Tiny direct search over all subsets of all raw substrings by size."""
    pool = sorted({w[i:j] for w in W for j in range(1,len(w)+1) for i in range(j)})
    for k in range(len(set(''.join(W)))+1):
        for D in combinations(pool,k):
            stats[0] += 1
            def ok(w):
                return not w or any(w.startswith(u) and ok(w[len(u):]) for u in D)
            if all(map(ok,W)):
                return k
    raise AssertionError


def rank(rows):
    basis = {}
    for row in rows:
        v = list(map(Fraction,row))
        for i in range(len(v)):
            if v[i]:
                if i not in basis:
                    basis[i] = [a/v[i] for a in v]
                    break
                v = [a-v[i]*b for a,b in zip(v,basis[i])]
    return len(basis)


def bounds(V,S):
    proj = [''.join(x for x in w if x in S) for w in V]
    P = [w for w in proj if w]
    return (rank([[w.count(x) for x in sorted(S)] for w in P]),
            len({w[0] for w in P}),len({w[-1] for w in P}),
            len({frozenset(w) for w in P}).bit_length(),
            len({frozenset(w for w in P if x in w) for x in S if any(x in w for w in P)}).bit_length())


def incidence(W,parses):
    """Check every claimed positive saving and every minimal subset in this witness."""
    A = set(''.join(W))
    D = {u for _,p in parses for u in p}
    for d in range(1,len(A)-len(D)+1):
        minimal = []
        for m in range(1,len(A-D)+1):
            for s in combinations(sorted(A-D),m):
                S = set(s)
                N = {u for u in D if S.intersection(u)}
                if len(N)>m-d or any(s<=S for s in minimal):
                    continue
                minimal.append(S)
                assert m>d and len(N)==m-d
                assert all(len(S.intersection(u))>=2 for u in N)
                for j in range(1,len(N)+1):
                    for part in combinations(N,j):
                        assert len(S.intersection(''.join(part)))>j
        assert minimal


def run():
    assert __debug__
    start = process_time()
    stats = [0]
    count = gains = robust = strict = 0
    cache = {}
    def direct(W):
        key = tuple(sorted(set(W)))
        if key not in cache:
            cache[key] = oracle(key,stats)
        return cache[key]
    # New domains. Include empty vocabularies, longer binary and ternary words.
    for alpha,length,size in [('ab',4,3),('abc',3,2),('abcd',2,3)]:
        forms = [''.join(p) for m in range(1,length+1) for p in product(alpha,repeat=m)]
        for n in range(size+1):
            for W in combinations(forms,n):
                exact = direct(W)
                result = solve(W)
                assert result and result[0]==solve(tuple(w[::-1] for w in W))[0]==exact
                incidence(W,result[3])
                count += 1
                A = set(''.join(W))
                estimates = bounds(W,A)
                assert max(estimates)<=exact
                gains += estimates[0]<exact
                for S,b,_ in result[2]:
                    assert max(bounds(W,S))<=b
                if n>=2:
                    deleted = min(direct(W[:j]+W[j+1:]) for j in range(n))
                    cheap = solve(W,1)[0]
                    assert cheap<=deleted==solve(W,1,whole=True)[0]
                    strict += cheap<deleted
                    robust += 1
            assert process_time()-start<30
    print('vocabularies, rank gains, omission checks, conservative misses',count,gains,robust,strict)
    for W in [('c','ab','acb'),('ab','ba'),('ab','ab','abab','ab'),
              ('a','ab'),('aa','ab'),('ab','cd','abcd'),('ab','cd','e'),
              ('abc','bac'),('ab','bc','ac'),('abcde',),('abcd','efgh'),
              ('ab','cd','ef'),('axy','bxy','cxy')]:
        result = solve(W)
        assert result[0]==direct(W)
        incidence(W,result[3])
        print(W,'K',result[0],'book',sorted({u for _,p in result[3] for u in p}),
              'peels',len(result[1]),'component minima',[b for _,b,_ in result[2]])
    for W,t in [(('c','cc','ab','ba','abab','baba'),1),
                (('c','cc','ccc','ab','acb','accb','acccb'),2),
                (('c','cc','ccc','ab','acb','accb','acccb'),3),
                (('a','aa'),1),(('a','a','a','b'),1),(('a','b'),1)]:
        exact = min(direct(v) for v in combinations(sorted(set(W)),len(set(W))-t))
        B = solve(W,t)
        assert B[0]<=exact==solve(W,t,whole=True)[0]
        print('delete',t,W,'floor',B[0],'worst',exact)
    assert solve(('ab','acb','c'),limit=1) is None
    assert solve(('ab','acb','c'))[0]==3 and solve(('ab','ab'))[0]==1
    assert solve(('c','ab','acb'))[2][0][1]==2
    assert solve(('a','a','a','b'),1,whole=True)[0]==1
    assert solve(('a','a','a','b'))[0]==2
    assert solve(('ab','cd','ef'))[0]==3
    assert solve(('a'*13,)) is None
    for i in range(3):
        W = ('c','ab','acb')
        z = solve(W)
        if i==0:
            z[1][0]=('c',('acb',))
        elif i==1:
            z[2][0][2].clear()
        else:
            z[3][1]=('ab',('a',))
        try:
            certify(W,0,z)
        except (AssertionError,KeyError):
            continue
        raise AssertionError('bad proof accepted')
    print('distinct oracle inputs, books visited',len(cache),stats[0],'CPU',round(process_time()-start,3))


if __name__=='__main__':
    run()
