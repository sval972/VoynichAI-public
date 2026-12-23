"""Exact interval-DAG routes. A unique word is not a unique partition."""
def validate_graph(n,edges,cap):
    if type(n) is not int or n<0 or type(cap) is not int or cap<0:
        raise ValueError('Nonnegative integer node extent and route cap')
    if not isinstance(edges,(list,tuple)):
        raise ValueError('Explicit edge list required')
    out=[]
    for e in edges:
        if not isinstance(e,(list,tuple)) or len(e)!=3:raise ValueError('Edge triple required')
        a,b,label=e
        if any(type(v) is not int for v in (a,b)) or not 0<=a<b<=n:raise ValueError('Bounded forward edges required')
        if label is not None and (type(label) is not str or not label):raise ValueError('Nonempty literal label or null')
        out.append((a,b,label))
    if len(out)!=len(set(out)):raise ValueError('Duplicate edge provenance')
    return sorted(out,key=lambda e:(e[0],e[1],e[2] is not None,e[2] or ''))

def solve(n,edges,cap=10000):
    ordered=validate_graph(n,edges,cap)
    by=[[] for _ in range(n+1)]
    for i,e in enumerate(ordered):by[e[0]].append(i)
    counts=[0]*(n+1);counts[n]=1
    for a in range(n-1,-1,-1):counts[a]=sum(counts[ordered[i][1]] for i in by[a])
    total=counts[0];routes=[];stack=[(0,[])]
    while stack and len(routes)<cap:
        node,path=stack.pop()
        if node==n:routes.append(path);continue
        for i in reversed(by[node]):
            if counts[ordered[i][1]]:stack.append((ordered[i][1],path+[i]))
    sequences=sorted({tuple(ordered[i][2] for i in p if ordered[i][2] is not None) for p in routes})
    complete=total<=cap
    if not complete:reason='CENSORED'
    elif not total:reason='NO_PATH'
    elif len(sequences)>1:reason='SEQUENCE_AMBIGUITY'
    elif total>1:reason='PARTITION_AMBIGUITY'
    elif not sequences[0]:reason='BLANK'
    else:reason='UNIQUE_ROUTE'
    return dict(status='COMPLETE' if complete else 'CENSORED',ordered_edges=[list(e) for e in ordered],suffix_route_counts=counts,exact_route_count=total,retained_routes=routes,retained_sequences=[list(s) for s in sequences],retained_sequences_exhaustive=complete,accepted_sequence=list(sequences[0]) if reason=='UNIQUE_ROUTE' else None,refused=reason!='UNIQUE_ROUTE',reason=reason)
