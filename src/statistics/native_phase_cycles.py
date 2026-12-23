"""Certify incompatibilities for every nontrivial period from observed word ranks."""
from collections import Counter,defaultdict
from math import gcd
import random


def panels(books):
    for v,rows in books.items():
        yield v,[(k,[words]) for k,words in sorted(rows.items())]
    common=sorted(set.intersection(*(set(rows) for rows in books.values())))
    yield "CONSENSUS",[(k,[rows[k] for rows in books.values()]) for k in common if len({len(rows[k]) for rows in books.values()})==1]


def graph(records,unique):
    labels={}
    edges=[]
    occurrences=[]
    for key,views in records:
        counts=[Counter(ws) for ws in views]
        line=labels.setdefault(("line",key),len(labels))
        for pos,words in enumerate(zip(*views,strict=True)):
            if unique and any(c[w]!=1 for c,w in zip(counts,words)):
                continue
            word=labels.setdefault(("word",words),len(labels))
            edges.append((line,word,pos))
            occurrences.append([*key,pos,list(words)])
    return edges,occurrences


def independent_gcd(edges):
    roots={}
    weights={}
    def root(i):
        roots.setdefault(i,i)
        weights.setdefault(i,0)
        value=0
        while i!=roots[i]:
            value+=weights[i]
            i=roots[i]
        return i,value
    out=0
    for u,v,d in edges:
        ru,du=root(u)
        rv,dv=root(v)
        if ru==rv:
            out=gcd(out,dv-du-d)
        else:
            roots[rv]=ru
            weights[rv]=d+du-dv
    return out


def forest(edges,order):
    roots={}
    def root(i):
        roots.setdefault(i,i)
        while roots[i]!=i:
            roots[i]=roots[roots[i]]
            i=roots[i]
        return i
    adjacency=defaultdict(list)
    chords=[]
    for i in order:
        u,v,d=edges[i]
        a,b=root(u),root(v)
        if a==b:
            chords.append(i)
        else:
            roots[b]=a
            adjacency[u].append((v,d,i))
            adjacency[v].append((u,-d,i))
    parent,depth,potential,link={},{},{},{}
    for start in adjacency:
        if start in parent: continue
        parent[start]=start
        depth[start]=potential[start]=0
        stack=[start]
        while stack:
            u=stack.pop()
            for v,d,i in adjacency[u]:
                if v in parent: continue
                parent[v],depth[v],potential[v],link[v]=u,depth[u]+1,potential[u]+d,i
                stack.append(v)
    out=[]
    for i in chords:
        u,v,d=edges[i]
        residual=abs(potential[v]-potential[u]-d)
        if residual==0: continue
        path=[i]
        while u!=v:
            if depth[u]>=depth[v]:
                path.append(link[u])
                u=parent[u]
            else:
                path.append(link[v])
                v=parent[v]
        out.append((residual,frozenset(path)))
    return out,potential


def pack(edges,seed):
    order=list(range(len(edges)))
    rng=random.Random(seed)
    if seed: rng.shuffle(order)
    certificates=[]
    first_gcd=0
    for iteration in range(12):
        cycles,_=forest(edges,order)
        d=0
        for delta,ids in cycles:
            d=gcd(d,delta)
        if not iteration: first_gcd=d
        if d!=1: break
        chosen=set()
        current=set()
        val=0
        # First prefer a single cycle proving failure for every period.
        for delta,ids in sorted(cycles,key=lambda x:(x[0]!=1,len(x[1]),x[0],tuple(sorted(x[1])))):
            if ids & chosen: continue
            joint=gcd(val,delta)
            if val and joint==val: continue
            current.update(ids)
            val=joint
            if val==1:
                certificates.append(sorted(current))
                chosen.update(current)
                current=set()
                val=0
        assert chosen
        order=[i for i in order if i not in chosen]
        rng.shuffle(order)
    return certificates,first_gcd


def two_phases(edges):
    if not edges: return [],{}
    incident=defaultdict(list)
    sides=[set(),set()]
    for u,v,j in edges:
        sides[0].add(u)
        sides[1].add(v)
        incident[u].append((v,j%2))
        incident[v].append((u,j%2))
    order=list(range(len(edges)))
    _,p=forest(edges,order)
    rng=random.Random(2298)
    starts=[{i:n%2 for i,n in p.items()},{i:0 for i in incident},{i:rng.randrange(2) for i in incident}]
    best=None
    for assignment in starts:
        for _ in range(16):
            changed=False
            for side in sides:
                for i in sorted(side):
                    votes=sum(assignment[v]^d for v,d in incident[i])
                    if 2*votes==len(incident[i]): continue
                    val=int(2*votes>len(incident[i]))
                    if assignment[i]!=val:
                        assignment[i]=val
                        changed=True
            if not changed: break
        errors=[i for i,(u,v,d) in enumerate(edges) if (assignment[v]-assignment[u]-d)%2]
        if best is None or len(errors)<len(best[0]): best=errors,dict(assignment)
    return best


def group(records,unique,audit):
    edges,occ=graph(records,unique)
    best=[]
    g=None
    for seed in (0,22981,22982):
        certs,divisor=pack(edges,seed)
        if g is None: g=divisor
        assert g==divisor
        if len(certs)>len(best): best=certs
    errors,assignment=two_phases(edges)
    assert len(best)<=len(errors)
    if audit:
        assert independent_gcd(list(reversed(edges)))==g
        seen=set()
        for ids in best:
            assert not seen.intersection(ids)
            seen.update(ids)
            assert independent_gcd([edges[i] for i in reversed(ids)])==1
        assert errors==[i for i,(u,v,d) in enumerate(edges) if (assignment[u]+d)%2!=assignment[v]]
    return dict(n=len(edges),gcd=g,lower=len(best),upper=len(errors),certificates=best,
                occurrence_edges=edges,occurrences=occ,two_phases=sorted(assignment.items()),exceptions=errors)


def assess(rows):
    counts={g:(r["n"],r["lower"],r["upper"]) for g,r in rows.items() if r["n"]}
    n=sum(r[0] for r in counts.values())
    if not n: return dict(status="INSUFFICIENT",n=0)
    low=sum(r[1] for r in counts.values())
    upper=sum(r[2] for r in counts.values())
    resolved=sum(r[1]>0 for r in counts.values())
    leaves=[(low-l)/(n-count) for count,l,u in counts.values() if count<n]
    smallest=min([low/n,*leaves])
    status="DISTRIBUTED_ANY_PERIOD_FLOOR" if n>=1000 and resolved>=8 and smallest>.01 else "LOCAL_CONTRADICTIONS" if low else "UNRESOLVED"
    return dict(status=status,n=n,groups=len(counts),affected=resolved,lower=low,upper=upper,
                lower_fraction=low/n,upper_fraction=upper/n,minimum_omission=smallest)
