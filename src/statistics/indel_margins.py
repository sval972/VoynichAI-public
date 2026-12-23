"""Exact partner-table law with fixed endpoint counts and legal insertion edges."""
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb


def components(edges):
    adjacency=defaultdict(set)
    for a,b in edges:
        adjacency[0,a].add((1,b))
        adjacency[1,b].add((0,a))
    pending=set(adjacency)
    for seed in sorted(adjacency):
        if seed not in pending:continue
        pending.remove(seed)
        stack=[seed]
        members=set()
        while stack:
            node=stack.pop()
            members.add(node)
            for nxt in adjacency[node]:
                if nxt in pending:
                    pending.remove(nxt)
                    stack.append(nxt)
        yield sorted((a,b) for side,a in members if side==0 for _,b in adjacency[0,a])


def force(row,col,allowed):
    fixed={}
    while True:
        available=sorted((a,b) for a,b in allowed if row[a] and col[b] and (a,b) not in fixed)
        row_options=defaultdict(list)
        col_options=defaultdict(list)
        for a,b in available:
            row_options[a].append(b)
            col_options[b].append(a)
        assert all(not n or row_options[a] for a,n in row.items())
        assert all(not n or col_options[b] for b,n in col.items())
        forced=next(((a,bs[0],row[a]) for a,bs in row_options.items() if len(bs)==1),None)
        if forced is None:
            forced=next(((aa[0],b,col[b]) for b,aa in col_options.items() if len(aa)==1),None)
        if forced is None:return fixed,available
        a,b,n=forced
        assert 0<n<=min(row[a],col[b])
        fixed[a,b]=n
        row[a]-=n
        col[b]-=n


def enumerate_component(observed,allowed,transpose=False):
    if transpose:
        book=Counter({(b,a):n for (a,b),n in observed.items()})
        allowed=sorted((b,a) for a,b in allowed)
    else:book=observed
    row,col=Counter(),Counter()
    for (a,b),n in book.items():
        row[a]+=n
        col[b]+=n
    fixed,free=force(row,col,allowed)
    neighbors=defaultdict(list)
    for a,b in free:neighbors[a].append(b)
    ordering=sorted(neighbors,key=lambda a:(len(neighbors[a]),a))
    table=Counter(fixed)
    totals=Counter()
    mass=count=states=0
    best=None
    witness=None
    canonical=sorted((b,a) if transpose else (a,b) for a,b in allowed)

    def visit(i,weight):
        nonlocal mass,count,best,witness,states
        states+=1
        if states>500000:raise RuntimeError("Exact component branching cap")
        if i==len(ordering):
            if any(col.values()):return
            count+=1
            if count>100000:raise RuntimeError("Exact component table cap")
            mass+=weight
            overlap=sum(min(n,book[e]) for e,n in table.items())
            if best is None or overlap<=best:
                vector=tuple(table[(b,a) if transpose else (a,b)] for a,b in canonical)
                if best is None or (overlap,vector)<(best,witness):best,witness=overlap,vector
            for e,n in table.items():totals[e]+=weight*n
            return
        a=ordering[i]
        options=neighbors[a]

        def assign(j,left,ways):
            nonlocal states
            states+=1
            if states>500000:raise RuntimeError("Exact component branching cap")
            if j==len(options):
                if left==0:visit(i+1,weight*ways)
                return
            b=options[j]
            lo=max(0,left-sum(col[q] for q in options[j+1:]))
            for n in range(lo,min(left,col[b])+1):
                if n:table[a,b]=n
                col[b]-=n
                assign(j+1,left-n,ways*comb(left,n))
                col[b]+=n
                if n:del table[a,b]
        assign(0,row[a],1)

    visit(0,1)
    assert mass>0 and count>0
    means={e:Fraction(totals[(e[1],e[0]) if transpose else e],mass) for e in canonical}
    return means,dict(tables=count,overlap=best,edges=[[*e,n] for e,n in zip(canonical,witness)])


def margins(observed,audit=False):
    rows=Counter()
    cols=Counter()
    for (a,b),n in observed.items():
        assert n>0 and len(a)+1==len(b)
        rows[a]+=n
        cols[b]+=n
    if audit:
        allowed={(a,b) for a in rows for b in cols if len(b)==len(a)+1 and
                 any(b[:i]+b[i+1:]==a for i in range(len(b)))}
    else:
        allowed={(a,b) for b in cols for a in {b[:i]+b[i+1:] for i in range(len(b))} if a in rows}
    assert set(observed)<=allowed
    expected={}
    certs=[]
    total_overlap=0
    for comp in components(allowed):
        sub=Counter({e:observed[e] for e in comp if observed[e]})
        means,cert=enumerate_component(sub,comp,audit)
        chosen={(a,b):n for a,b,n in cert["edges"]}
        assert sum(min(n,chosen[e]) for e,n in sub.items())==cert["overlap"]
        for idx in (0,1):
            original=Counter();evidence=Counter();feasible=Counter()
            for e,n in sub.items():original[e[idx]]+=n
            for e,n in means.items():evidence[e[idx]]+=n
            for e,n in chosen.items():feasible[e[idx]]+=n
            assert original==evidence==feasible
        total_overlap+=cert["overlap"]
        expected.update(means)
        certs.append(cert)
    return expected,dict(total=sum(rows.values()),minimum_overlap=total_overlap,
                         legal_edges=len(allowed),observed_edges=len(observed),
                         expectations=[[*e,n.numerator,n.denominator] for e,n in sorted(expected.items())],
                         components=certs)
