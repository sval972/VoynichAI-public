"""Forced equal states for deterministic word-driven transitions with disjoint dictionaries."""
from collections import Counter,defaultdict
from hashlib import sha256
import random
from src.statistics.native_phase_cycles import panels


def project(records):
    words={}
    lines=[]
    for k,views in records:
        forms=list(zip(*views,strict=True))
        ids=[words.setdefault(w,len(words)) for w in forms]
        pairs=[(u,v) for i,(u,v) in enumerate(zip(ids,ids[1:]))
               if all(a!=b for a,b in zip(forms[i],forms[i+1]))]
        lines.append((k,ids,pairs))
    return lines,sorted(words,key=words.get)


def components(pairs,audit):
    # H(word) is the current state, O(word) the deterministic next state.
    # The observed edge w,v states O(w) == H(v).
    if audit:
        adj=defaultdict(set)
        for u,v in pairs:
            adj[~u].add(v)
            adj[v].add(~u)
        labels={}
        for node in sorted(adj):
            if node in labels: continue
            stack=[node]
            labels[node]=node
            while stack:
                for v in adj[stack.pop()]:
                    if v not in labels:
                        labels[v]=node
                        stack.append(v)
        return labels
    roots={}
    def root(u):
        roots.setdefault(u,u)
        while u!=roots[u]:
            roots[u]=roots[roots[u]]
            u=roots[u]
        return u
    for u,v in pairs:
        a,b=root(~u),root(v)
        if a!=b: roots[b]=a
    return {u:root(u) for u in roots}


def partition(bank,seed):
    names=sorted(bank)
    random.Random(seed).shuffle(names)
    return [names[i::3] for i in range(3)]


def equal(labels,pair):
    u,v=pair
    return u in labels and v in labels and labels[u]==labels[v]


def bank_test(bank,queries,seed,audit,draws=12):
    donor_edges=set.union(set(),*(pairs for words,pairs in bank.values()))
    donor_words=set.union(set(),*(words for words,pairs in bank.values()))
    maps=components(donor_edges,audit)
    # Work on unique eligible edges, retain independent occurrence counts by group later.
    query_types={p for counts in queries.values() for p in counts}
    full={p for p in query_types if equal(maps,p)}
    robust={}
    partitions=[]
    for j in range(draws):
        parts=partition(bank,seed+j)
        partitions.append(parts)
        labels=[components(set.union(set(),*(bank[u][1] for u in names)),audit) for names in parts]
        for p in full-robust.keys():
            if all(equal(m,p) for m in labels):
                robust[p]=j
    stats={}
    for group,counts in queries.items():
        panels={}
        for tag,items in (("ALL",counts),("UNSEEN_PAIR",{
                p:n for p,n in counts.items() if p not in donor_edges and all(w in donor_words for w in p)})):
            panels[tag]=[sum(items.values()),sum(n for p,n in items.items() if p in full),
                         sum(n for p,n in items.items() if p in robust)]
        stats[group]=panels
    return stats,dict(partitions=partitions,decisions=[[u,v,(u,v) in full,robust.get((u,v))] for u,v in sorted(query_types)])


def banks(lines,folds,mode):
    if mode=="LOCAL":
        by=defaultdict(list)
        for row in lines: by[row[0][0]].append(row)
        for g,rows in sorted(by.items()):
            bank={k:(set(ids),set(pairs)) for k,ids,pairs in rows}
            yield g,bank,{g:Counter(p for k,ids,pairs in rows for p in pairs)}
    else:
        for fold in range(5):
            bank=defaultdict(lambda:(set(),set()))
            qs=defaultdict(Counter)
            for (g,p,k),ids,pairs in lines:
                if folds[g]==fold:
                    qs[g].update(pairs)
                else:
                    bank[g][0].update(ids)
                    bank[g][1].update(pairs)
            yield str(fold),dict(bank),dict(qs)


def seed(view,mode,bank):
    return int.from_bytes(sha256((view+mode+bank).encode()).digest()[:8],"big")


def summary(groups,tag):
    counts=[data[tag] for data in groups.values() if data[tag][0]]
    if not counts:
        return dict(status="INSUFFICIENT",n=0)
    n,full,robust=map(sum,zip(*counts))
    r=robust/n
    lows=[r,*[(robust-c)/(n-a) for a,b,c in counts if a<n]]
    affected=sum(c>0 for a,b,c in counts)
    supported=n>=300 and affected>=8
    status="MAJORITY_FORCED" if supported and min(lows)>.5 else "TEN_PERCENT_FORCED" if supported and min(lows)>.10 else "UNRESOLVED"
    return dict(status=status,n=n,groups=len(counts),affected=affected,full=full,robust=robust,
                full_fraction=full/n,robust_fraction=r,minimum_omission=min(lows),
                group_equal_robust=sum(c/a for a,b,c in counts)/len(counts))
