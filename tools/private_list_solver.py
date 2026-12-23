"""Finite private-alphabet list certificates. Input: opaque panels of bags only."""
from collections import Counter
from itertools import combinations, permutations
import random

def signature(b):return tuple(sorted(Counter(b).values()))

def histogram(panels):
    needed=Counter()
    for p in panels:needed|=Counter(signature(b) for b in p)
    return needed.total()

def joint(a,b):
    x,y=Counter(a),Counter(b)
    return tuple(sorted((x[i],y[i]) for i in x.keys()|y.keys()))

def graph(a,b):
    nodes=[(i,j) for i,x in enumerate(a) for j,y in enumerate(b) if signature(x)==signature(y)]
    edges=[set() for _ in nodes]
    ja={(i,k):joint(a[i],a[k]) for i in range(len(a)) for k in range(len(a))}
    jb={(j,l):joint(b[j],b[l]) for j in range(len(b)) for l in range(len(b))}
    for u,(i,j) in enumerate(nodes):
        for v in range(u):
            k,l=nodes[v]
            if i!=k and j!=l and ja[i,k]==jb[j,l]:
                edges[u].add(v);edges[v].add(u)
    return nodes,edges

def color(active,edges):
    groups=[]
    for v in sorted(active,key=lambda v:(-len(edges[v]&active),v)):
        for g in groups:
            if not edges[v].intersection(g):
                g.append(v);break
        else:groups.append([v])
    return groups

def bound_tree(edges,limit,target):
    used=0
    def visit(active,threshold):
        nonlocal used
        used+=1
        groups=color(active,edges)
        leaf=[0,groups]
        if len(groups)<=threshold or used>=limit or not active:return len(groups),leaf
        v=max(active,key=lambda i:(len(edges[i]&active),-i))
        # An achievable clique cannot certify a small upper limit. Both branches
        # remain covered even when a recursive search has spent the node budget.
        k,yes=visit(active&edges[v],threshold-1)
        if k+1>=len(groups) or used>=limit:return len(groups),leaf
        l,no=visit(active-{v},threshold)
        new=max(k+1,l)
        return (new,[1,v,yes,no]) if new<len(groups) else (len(groups),leaf)
    return visit(set(range(len(edges))),target)

def mapped(p,key):
    return Counter(tuple(sorted(key[x] for x in b)) for b in p)

def construction(panels,work):
    freq=[Counter(x for b in p for x in b) for p in panels]
    width=max(len(f) for f in freq)
    keys=[[0]*len(f) for f in freq]
    for f,k in zip(freq,keys):
        assert sorted(f)==list(range(len(f)))
        for i,x in enumerate(sorted(f,key=lambda x:(-f[x],x))):k[x]=i
    stocks=[mapped(p,k) for p,k in zip(panels,keys)]
    rng=random.Random(2404)
    def union(banks):
        out=Counter()
        for c in banks:out|=c
        return out
    for _ in range(3 if work else 0):
        changed=False
        for i in sorted(range(len(panels)),key=lambda i:(-len(panels[i]),i)):
            other=union(stocks[:i]+stocks[i+1:])
            old=keys[i];bestsize=(other|stocks[i]).total()
            if width<=5:
                trials=permutations(range(width),len(old))
            else:
                trials=[]
                for a in range(len(old)):
                    for v in range(width):
                        if v==old[a]:continue
                        k=old.copy()
                        if v in old:k[old.index(v)]=old[a]
                        k[a]=v;trials.append(k)
                rng.shuffle(trials);trials=trials[:160]
            for key in trials:
                stock=mapped(panels[i],key);n=(other|stock).total()
                if n<bestsize:
                    bestsize=n;keys[i]=list(key);stocks[i]=stock;changed=True
        if not changed:break
    common=sorted(union(stocks).elements())
    return dict(maps=keys,items=common)

def solve(panels,cap=30,work=True,node_cap=96,checkpoint=None):
    n=max(map(len,panels));floor=max(n,histogram(panels))
    base=construction(panels,False)
    result=dict(histogram=histogram(panels),pair_proofs=[],construction=base)
    def publish():
        old=list(result['construction']['items'])
        padded=old+[(0,)]*max(0,cap-len(old))
        result['construction']['items']=padded
        result['interval']=[max(cap,floor),len(padded)]
        result['decision']='excluded' if floor>cap else 'constructed' if len(padded)<=cap else 'unresolved'
        if checkpoint:checkpoint(result)
        result['construction']['items']=old
    publish()
    for i,j in sorted(combinations(range(len(panels)),2),key=lambda ij:-sum(len(panels[k]) for k in ij)):
        total=len(panels[i])+len(panels[j])
        if floor>cap or total<=max(floor,cap) or not work:continue
        nodes,edges=graph(panels[i],panels[j])
        upper,tree=bound_tree(edges,node_cap,total-cap-1)
        if total-upper>floor:
            result['pair_proofs'].append(dict(panels=[i,j],upper=upper,tree=tree))
            floor=total-upper
            publish()
    if work and floor<=cap and len(base['items'])>cap:result['construction']=construction(panels,True)
    # Missing slots may be distinct unrestricted entries, even if all lists
    # are shorter than the nominal panel. Give new items an existing sign.
    items=result['construction']['items']
    while len(items)<cap:items.append((0,))
    result['interval']=[max(cap,floor),len(items)]
    result['decision']='excluded' if floor>cap else 'constructed' if len(items)<=cap else 'unresolved'
    return result
