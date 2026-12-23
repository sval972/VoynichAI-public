"""Integer certificates for context-independent, single-indel canonicalization."""
from collections import Counter,defaultdict
from itertools import combinations


def counts(records,audit=False):
    books=defaultdict(Counter)
    for r in records:
        words=r["text"].split()
        book=books[r["group"]]
        if audit:
            for a,b in combinations(words,2):
                x,y=sorted((a,b),key=len)
                if len(y)==len(x)+1 and any(y[:i]+y[i+1:]==x for i in range(len(y))):
                    book[x,y]+=1
        else:
            freq=Counter(words)
            for y in freq:
                for x in {y[:i]+y[i+1:] for i in range(len(y))}:
                    if x in freq:book[x,y]+=freq[x]*freq[y]
    return {g:[[x,y,n] for (x,y),n in sorted(c.items())] for g,c in sorted(books.items())}


def components(edges):
    adjacency=defaultdict(list)
    for i,(a,b) in enumerate(edges):
        adjacency[a].append(i);adjacency[b].append(i)
    unseen=set(adjacency)
    for seed in sorted(adjacency):
        if seed not in unseen:continue
        stack=[seed];unseen.remove(seed);edge_ids=set()
        while stack:
            node=stack.pop()
            for i in adjacency[node]:
                edge_ids.add(i)
                a,b=edges[i]
                nxt=b if node==a else a
                if nxt in unseen:unseen.remove(nxt);stack.append(nxt)
        yield sorted(edge_ids)


def path_triples(edges):
    adj=defaultdict(set)
    for i,(a,b) in enumerate(edges):
        assert len(b)==len(a)+1
        adj[a].add(i);adj[b].add(i)
    # Bipartiteness excludes triangles. Distinct side-edges therefore have four vertices.
    paths=[tuple(sorted((x,i,y))) for i,(a,b) in enumerate(edges) for x in adj[a]-{i} for y in adj[b]-{i}]
    return sorted(paths)


def is_star(edges):
    degree=Counter(v for e in edges for v in e)
    return all(degree[a]<=1 or degree[b]<=1 for a,b in edges)


def exact(edges,weights,paths,audit=False):
    m=len(edges);all_mask=(1<<m)-1
    bad=[sum(1<<i for i in p) for p in paths]
    best_loss=sum(weights);best_keep=0
    for mask in range(all_mask+1):
        omitted=[i for i in range(m) if not (mask>>i)&1]
        loss=sum(weights[i] for i in omitted)
        if loss>=best_loss:continue
        if audit:valid=is_star([edge for i,edge in enumerate(edges) if (mask>>i)&1])
        else:valid=not any(mask&path==path for path in bad)
        if valid:best_loss,best_keep=loss,mask
    return best_loss,[i for i in range(m) if (best_keep>>i)&1]


def certificate(edges,weights,audit=False):
    paths=path_triples(edges)
    if not paths:return dict(method="STAR",lower=0,upper=0,keep=list(range(len(edges))),pack=[])
    if len(edges)<=12:
        loss,keep=exact(edges,weights,paths,audit)
        return dict(method="EXACT",lower=loss,upper=loss,keep=keep,pack=[])
    incident=defaultdict(list)
    for path in paths:
        for i in path:incident[i].append(path)
    order=sorted(range(len(edges)),key=lambda i:(-weights[i],i))
    def extend(keep):
        keep=set(keep)
        for i in order:
            if i in keep:continue
            keep.add(i)
            if any(all(v in keep for v in path) for path in incident[i]):keep.remove(i)
        return keep
    retained=extend(set());best_charge=0;best_pack=[]
    for iterable in (paths,reversed(paths)):
        residual=weights.copy();pack=[]
        for path in iterable:
            charge=min(residual[i] for i in path)
            if charge:
                for i in path:residual[i]-=charge
                pack.append([*path,charge])
        amount=sum(p[3] for p in pack)
        if amount>best_charge:best_charge,best_pack=amount,pack
        keep=extend({i for i,r in enumerate(residual) if r})
        if sum(weights[i] for i in keep)>sum(weights[i] for i in retained):retained=keep
    return dict(method="BOUNDS",lower=best_charge,upper=sum(weights)-sum(weights[i] for i in retained),
                keep=sorted(retained),pack=best_pack)


def assignment(edges,keep):
    chosen=[edges[i] for i in keep]
    assert is_star(chosen)
    mapping={v:v for e in edges for v in e}
    for comp in components(chosen):
        count=Counter(v for i in comp for v in chosen[i])
        center=min(count,key=lambda v:(-count[v],v))
        for v in count:mapping[v]=center
    return mapping


def case(counter,audit=False,budget=lambda:None):
    edges=sorted(counter);low=high=0
    witnesses=[]
    for comp in components(edges):
        budget()
        local=[edges[i] for i in comp]
        weights=[counter[e] for e in local]
        cert=certificate(local,weights,audit)
        lookup=assignment(local,cert["keep"])
        lost=sum(w for (a,b),w in zip(local,weights) if lookup[a]!=lookup[b])
        assert lost==cert["upper"] and 0<=cert["lower"]<=lost
        if cert["method"]=="BOUNDS":
            used=Counter()
            for *ids,charge in cert["pack"]:
                selected=[local[i] for i in ids]
                assert len(set(ids))==3 and sorted(Counter(v for e in selected for v in e).values())==[1,1,2,2]
                for i in ids:used[i]+=charge
            assert all(w<=weights[i] for i,w in used.items())
            assert sum(used.values())==3*cert["lower"]
        low+=cert["lower"];high+=lost
        witnesses.append(dict(edges=[[*e,w] for e,w in zip(local,weights)],mapping=lookup,certificate=cert))
    return dict(total=sum(counter.values()),types=len({v for e in edges for v in e}),edges=len(edges),
                lower=low,upper=high,components=witnesses)


def evaluate(book,audit=False,budget=lambda:None,checkpoint=lambda group,summary:None):
    groups={g:Counter({(a,b):n for a,b,n in rows}) for g,rows in book.items()}
    total=sum(groups.values(),Counter())
    full=case(total,audit,budget)
    checkpoint("FULL",full)
    support=full["total"]>=100 and full["edges"]>=50 and sum(bool(v) for v in groups.values())>=20
    if not support:return dict(status="INSUFFICIENT_SUPPORT",full=full,deletions={})
    deletes={}
    for g,counts in groups.items():
        deletes[g]=case(total-counts,audit,budget)
        checkpoint(g,deletes[g])
    all_cases=[full,*deletes.values()]
    if all(c["lower"]*10>c["total"] for c in all_cases):status="NINETY_PERCENT_EXCLUDED"
    elif all(c["upper"]*10<=c["total"] for c in all_cases):status="NINETY_PERCENT_CONSTRUCTIBLE"
    else:status="OPEN_OR_MIXED"
    return dict(status=status,full=full,deletions=deletes)
