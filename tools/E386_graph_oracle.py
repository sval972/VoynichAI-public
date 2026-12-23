"""Independent oracle: subsets of edges, then chain reconstruction."""
from itertools import combinations
def oracle(n,edges,cap=10000):
    es=sorted(edges,key=lambda e:(e[0],e[1],e[2] is not None,e[2] or ''))
    paths=[]
    for size in range(len(es)+1):
        for subset in combinations(range(len(es)),size):
            p=sorted(subset,key=lambda i:es[i][0]);node=0;good=True
            for i in p:
                if es[i][0]!=node:good=False;break
                node=es[i][1]
            if good and node==n:paths.append(p)
    paths.sort();total=len(paths);kept=paths[:cap]
    seq=sorted({tuple(es[i][2] for i in p if es[i][2] is not None) for p in kept})
    if total>cap:reason='CENSORED'
    elif total==0:reason='NO_PATH'
    elif len(seq)>1:reason='SEQUENCE_AMBIGUITY'
    elif total>1:reason='PARTITION_AMBIGUITY'
    elif not seq[0]:reason='BLANK'
    else:reason='UNIQUE_ROUTE'
    # Suffix counts independently: every edge subset starting at each node.
    suffix=[]
    for start in range(n+1):
        count=0
        for mask in range(1<<len(es)):
            node=start;good=True
            for i in range(len(es)):
                if mask>>i&1:
                    if es[i][0]!=node:good=False;break
                    node=es[i][1]
            count+=good and node==n
        suffix.append(count)
    return dict(status='COMPLETE' if total<=cap else 'CENSORED',ordered_edges=[list(e) for e in es],suffix_route_counts=suffix,exact_route_count=total,retained_routes=kept,retained_sequences=[list(s) for s in seq],retained_sequences_exhaustive=total<=cap,accepted_sequence=list(seq[0]) if reason=='UNIQUE_ROUTE' else None,refused=reason!='UNIQUE_ROUTE',reason=reason)
