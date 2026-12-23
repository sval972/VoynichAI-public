"""Invented alignment checks only. No inputs."""
from functools import lru_cache
from itertools import combinations,product

def compatible(a,b):
    # ordinal, panels and annotations do not identify a physical object.
    return all(a.get(k) is None or b.get(k) is None or a[k]==b[k]
               for k in ('same_scope_leaf_count','center_status','sewing_signature'))

def align(a,b,anchors):
    n,m=len(a),len(b)
    must=frozenset(anchors)
    if any(not (0<=i<n and 0<=j<m) for i,j in must):raise ValueError
    @lru_cache(None)
    def rec(i,j):
        if (i,j)==(n,m):return set(),set()
        opts=[]
        if i<n and all(x!=i for x,y in must):opts.append(rec(i+1,j))
        if j<m and all(y!=j for x,y in must):opts.append(rec(i,j+1))
        if i<n and j<m and compatible(a[i],b[j]) and all((i==x)==(j==y) for x,y in must):
            t=rec(i+1,j+1)
            if t is not None:opts.append((t[0]|{(i,j)},t[1]|{(i,j)}))
        good=[x for x in opts if x is not None]
        if good:return set.union(*(x[0] for x in good)), set.intersection(*(x[1] for x in good))
    return rec(0,0)

def minimal_conflict(a,b,anchors):
    for k in range(len(anchors)+1):
        for s in combinations(sorted(anchors),k):
            if align(a,b,s) is None:return s
    return None

def brute(a,b,req):
    out=[]
    for k in range(min(len(a),len(b))+1):
        for xs in combinations(range(len(a)),k):
            for ys in combinations(range(len(b)),k):
                s=set(zip(xs,ys))
                if not set(req)<=s:continue
                if any(a[i].get(f)!=b[j].get(f) and None not in (a[i].get(f),b[j].get(f))
                       for i,j in s for f in ['center_status','sewing_signature','same_scope_leaf_count']):continue
                out.append(s)
    if out:return set.union(*out),set.intersection(*out)

def invented():
    def ledger(s):return [dict(ordinal=n) for n in s]
    a=ledger('123');b=ledger('345')
    all3={(0,0),(1,1),(2,2)}
    assert align(a,b,all3)==(all3,all3)
    b=ledger('451');b[1]['panels']=9
    assert align(a,b,all3)==(all3,all3)
    b=ledger('3456')
    anchors={(0,0),(2,3)}
    assert align(a,b,anchors)==(anchors|{(1,1),(1,2)},anchors)
    assert align(a,b,anchors|{(1,2)})[1]==anchors|{(1,2)}
    assert not align(a,b,())[1] and len(align(a,b,())[0])==12
    a[2]['center_status']='absent';b[3]['center_status']='intact'
    assert minimal_conflict(a,b,anchors)==((2,3),)
    assert minimal_conflict(a,b,[(0,2),(1,1),(2,0)])==((0,2),(1,1))
    b[3].clear()
    b[3]['remnants']=2
    assert align(a,b,anchors) is not None
    for f in ('same_scope_leaf_count','sewing_signature'):
        assert align([{f:'u'}],[{f:'v'}],{(0,0)}) is None
    checks=0
    for n,m in product(range(4),repeat=2):
        pairs=list(product(range(n),range(m)))
        for k in range(3):
            for req in combinations(pairs,k):
                for flags in product((None,'absent','intact'),repeat=n+m):
                    s=[dict(center_status=v) for v in flags]
                    assert align(s[:n],s[n:],req)==brute(s[:n],s[n:],req)
                    checks+=1
    print(checks,'artificial alignment checks passed')
if __name__=='__main__':invented()
