"""Standalone arithmetic diagnostic. No study imports. Self-test uses inventions."""
from collections import Counter,defaultdict
from itertools import product,combinations
from math import gcd
from random import Random
from time import process_time


def rank(rows,upper):
    # Sparse exact elimination. A full independent minor modulo p certifies Q rank.
    def elimination(p):
        pivots={}
        for r in rows:
            v={i:z for i,z in enumerate(r) if z}
            if p:
                v={i:z%p for i,z in v.items() if z%p}
            while v:
                i=min(v)
                if i not in pivots:
                    pivots[i]=v
                    if len(pivots)==upper:
                        return upper
                    break
                b=pivots[i]
                m,n=b[i],v[i]
                v={j:v.get(j,0)*m-b.get(j,0)*n for j in v.keys()|b.keys()}
                if p:
                    v={j:z%p for j,z in v.items() if z%p}
                else:
                    g=gcd(*v.values()) or 1
                    v={j:z//g for j,z in v.items() if z}
        return len(pivots)
    if upper==0:
        return 0
    small=elimination(65537)
    if small==upper:
        return small
    r=elimination(0)
    assert small<=r<=upper
    return r


def candidate(words,x):
    rows=[(w,[i for i,z in enumerate(w) if z==x]) for w in words]
    for d in (-1,1):
        adj={w[i+d] if 0<=i+d<len(w) else None for w,I in rows for i in I}
        if len(adj)==1 and adj.isdisjoint({x,None}):
            y=adj.pop()
            return y+x if d==-1 else x+y
    g=gcd(*(len(I) for w,I in rows))
    for m in range(2,g+1):
        if g%m==0:
            pieces={w[I[i]:I[i+m-1]+1] for w,I in rows for i in range(0,len(I),m)}
            if len(pieces)==1:
                return pieces.pop()
    return None


def verify_bearing(words,x,hit):
    # All possible compounds from a shortest word. Independent backwards path DP.
    def covers(w,u):
        ends={len(w)}
        for i in range(len(w)-1,-1,-1):
            if (w[i]!=x and i+1 in ends) or (i+len(u) in ends and w.startswith(u,i)):
                ends.add(i)
        return 0 in ends
    v=words[0]
    assert all(x in w and len(w)>=len(v) for w in words)
    pieces={v[i:j] for j in range(2,len(v)+1) for i in range(j-1) if x in v[i:j]}
    valid={u for u in pieces if all(covers(w,u) for w in words)}
    assert bool(valid)==bool(hit) and (not valid or hit in valid)


def pack(edges):
    # Alternating-path search plus a vertex cover of equal size.
    graph=defaultdict(set)
    for i,(a,b) in enumerate(sorted(edges)):
        assert a or b
        graph[a or i].add(b or i)
    left,right={},{}
    while True:
        path={}
        queue=[x for x in graph if x not in left]
        reached=set(queue)
        end=None
        for x in queue:
            for y in graph[x]:
                if y in path:
                    continue
                path[y]=x
                if y not in right:
                    end=y
                    break
                u=right[y]
                if u not in reached:
                    reached.add(u)
                    queue.append(u)
            if end is not None:
                break
        if end is None:
            assert len(right)==len(left)==len(graph)-len(reached)+len(path)
            assert all(y in graph[x] and right[y]==x for x,y in left.items())
            assert all(graph[x]<=path.keys() for x in reached)
            return len(left)
        while end is not None:
            x=path[end]
            last=left.get(x)
            right[end]=x
            left[x]=end
            end=last


def forced(words,x,n,r0):
    # Called only after all one-bearing possibilities failed.
    if x in words or r0==n-1:
        return True
    parts=[set(),set(),set()]
    for w in words:
        j,k=w.index(x),w.rindex(x)
        for a,i in enumerate((j,k)):
            parts[a].add((w[i-1] if i else '',w[i+1:i+2]))
        if j==k:
            parts[2].add((w[j-1] if j else '',w[j+1:j+2]))
    return max(pack(g) for g in parts)+r0>n


def diagnose(tokens):
    counts=Counter(''.join(tokens))
    alphabet=sorted(counts)
    n=len(alphabet)
    V=sorted(set(tokens),key=lambda s:(len(s),s))
    matrix=sorted({tuple(w.count(x) for x in alphabet) for w in V},key=sum)
    r=rank(matrix,n)
    remaining=set(alphabet)
    for _ in alphabet:
        edges=[remaining.intersection(w) for w in V]
        drop={next(iter(e)) for e in edges if len(e)==1}
        if not drop:
            break
        remaining-=drop
    hits=set()
    with_x={x:[w for w in V if x in w] for x in alphabet}
    for x,W in with_x.items():
        u=candidate(W,x)
        verify_bearing(W,x,u)
        if u:
            hits.add(x)
    # A complete one-bearing tiling exists exactly on a hit. Other words are literal.
    classified='compound' if hits else 'literal'
    if not hits:
        for i,x in enumerate(alphabet):
            if x in with_x[x]:
                continue
            r0=rank([row for row in matrix if not row[i]],n-1)
            if not forced(with_x[x],x,n,r0):
                classified='unresolved'
                break
    return dict(n=n,rank=r,types=len(V),positions=sum(counts.values()),hits=len(hits),
                hapax_hits=sum(counts[x]==1 for x in hits),hapax=sum(v==1 for v in counts.values()),
                only_hapax=bool(hits) and all(counts[x]==1 for x in hits),
                only_type_singletons=bool(hits) and all(sum(w.count(x) for w in V)==1 for x in hits),
                peel_remainder=len(remaining),peel_literal=not remaining and not hits,classification=classified)


def transform(tokens,arm):
    counts=Counter(''.join(tokens))
    A=sorted(counts)
    assert len(A)>=2 and all(tokens)
    x,y=sorted(A,key=lambda c:(-counts[c],c))[:2]
    shift=dict(zip(A,A[1:]+A[:1]))
    code={z:(z+shift[z] if arm=='cycle' else x+y if arm=='pair' and z==x else z) for z in A}
    rendered=[''.join(code[z] for z in w) for w in tokens]
    # Independent inverse, including every boundary, successor and usage.
    seen=Counter()
    planted=set()
    freq=sorted(A,key=lambda z:(sum(w.count(z) for w in tokens),-ord(z)),reverse=True)
    assert [x,y]==freq[:2]
    assert len(rendered)==len(tokens) and set(''.join(rendered))==set(A)
    for w,b in zip(tokens,rendered,strict=True):
        i=0
        original=[]
        while i<len(b):
            z=b[i]
            size=1
            if arm=='cycle':
                assert b[i+1]==A[(A.index(z)+1)%len(A)]
                size=2
            elif arm=='pair' and z==freq[0]:
                assert b[i+1]==freq[1]
                size=2
            original.append(z)
            seen[z]+=1
            planted.add(b[i:i+size])
            i+=size
        assert ''.join(original)==w
        assert len(b)==len(w)+(len(w) if arm=='cycle' else w.count(x) if arm=='pair' else 0)
    assert seen==counts and len(planted)==len(A) and planted==set(code.values())
    assert len(set(rendered))==len(set(tokens))
    return rendered


def trio(tokens):
    out={}
    for arm in ('literal','pair','cycle'):
        data=transform(tokens,arm)
        r=diagnose(data)
        if arm!='literal':
            assert not r['peel_literal'] and r['classification']!='literal'
        if arm=='pair':
            assert r['hits']>0 and r['classification']=='compound'
            assert r['rank']==out['literal']['rank']
        if arm=='cycle':
            assert r['peel_remainder']==r['n'] and r['hapax']==0
            diff=out['literal']['rank']-r['rank']
            assert 0<=diff<=int(r['n']%2==0)
            if out['literal']['rank']==r['n']:
                assert diff==int(r['n']%2==0)
        out[arm]=r
    return out


def tests():
    assert __debug__
    assert rank([(1,2),(1,2+65537)],2)==2
    assert rank([(65537,0),(1,0)],2)==1
    assert rank([(1,1,0),(0,1,1),(1,2,1)],3)==2
    for a in ('ab','abc','abcd'):
        R=trio(list(a))
        assert R['literal']['classification']=='literal'
        assert R['cycle']['classification']=='unresolved'
    assert trio(['abc'])['cycle']['classification']=='compound'
    assert diagnose(['aa','aaaa'])['hits']==1
    assert diagnose(['a','b','abc'])['only_hapax']
    assert diagnose(['a','b','abc','abc'])['only_type_singletons']
    assert not diagnose(['a','b','abc','abc'])['only_hapax']
    assert diagnose(['ab','ba','c','d'])['classification']=='unresolved'
    assert diagnose(['ab','ba','a'])['peel_literal']
    pool=[a+b for a in '01_' for b in '23_' if a+b!='__']
    for mask in range(256):
        edges={tuple(c.replace('_','') for c in e) for i,e in enumerate(pool) if mask>>i&1}
        correct=max(r for r in range(len(edges)+1) if any(all(len(z)==len(set(z)) for z in
                    ([a for a,b in T if a],[b for a,b in T if b])) for T in combinations(edges,r)))
        assert pack(edges)==correct
    words=[''.join(p) for n in range(1,4) for p in product('ab',repeat=n)]
    for W in combinations(words,3):
        if len(set(''.join(W)))>1:
            trio(W)
    print('inventions pass')
    rng=Random(317)
    a='abcdefghijklmnopqrstuvwxyzABCDEF'
    data=[''.join(rng.choices(a,k=rng.randrange(2,12))) for _ in range(1154)]
    t=process_time()
    for n in (149,315,502,1154):
        trio(data[:n])
    print('one synthetic block all sizes CPU',process_time()-t)


if __name__=='__main__':
    tests()
