"""Grid-cell/source-row overlap and forward path counting, no producer imports."""
import heapq
from fractions import Fraction as F
def canon(points):
    if len(set(map(tuple,points)))!=len(points) or any(len(p)!=2 or any(type(v) is not int for v in p) for p in points):raise ValueError('Exact integer membership')
    if not points:return (),[0,0],[0,0]
    x=min(p[0] for p in points);y=min(p[1] for p in points);p=tuple(sorted((a-x,b-y) for a,b in points));return p,[x,y],[max(a for a,b in p)+1,max(b for a,b in p)+1]
def normalized_bits(points,grid=32):
    pts,origin,size=canon(points)
    if not pts:return 0
    extent=max(size);rows={}
    for x,y in pts:rows[y]=rows.get(y,0)|(1<<x)
    windows=[]
    for gx in range(grid):
        left=gx*extent//grid;right=((gx+1)*extent+grid-1)//grid;windows.append(((1<<(right-left))-1)<<left)
    result=0
    for gy in range(grid):
        bottom=gy*extent//grid;top=((gy+1)*extent+grid-1)//grid;union=0
        for py in range(bottom,top):union|=rows.get(py,0)
        for gx,window in enumerate(windows):
            if union&window:result|=1<<(gy*grid+gx)
    return result
def score_record(bits,templates,index):
    ss={k:F((bits&v).bit_count(),(bits|v).bit_count()) if bits|v else F(0) for k,v in templates.items()};ordered=sorted(ss.values(),reverse=True);best=ordered[0];second=ordered[1];top=sorted(k for k,v in ss.items() if v==best);margin=best-second;accept=bits!=0 and len(top)==1 and best>=F(4,5) and margin>=F(1,10)
    d=dict(top_labels=top,accepted_label=top[0] if accept else None,best=[best.numerator,best.denominator],second=[second.numerator,second.denominator],margin=[margin.numerator,margin.denominator],query_nonempty=bits!=0,refused=not accept)
    return dict(id=index,bits_hex=hex(bits),foreground_grid_cells=bits.bit_count(),scores={k:[v.numerator,v.denominator] for k,v in ss.items()},decision=d)
def graph_oracle(n,edges,cap):
    es=sorted([tuple(e) for e in edges],key=lambda e:(e[0],e[1],e[2] is not None,e[2] or ''));suffix=[]
    for start in range(n+1):
        forward=[0]*(n+1);forward[start]=1
        for a,b,label in es:forward[b]+=forward[a]
        suffix.append(forward[n])
    total=suffix[0];paths=[];heap=[((),0)]
    while heap and len(paths)<cap:
        p,node=heapq.heappop(heap)
        if node==n:paths.append(list(p));continue
        for i,(a,b,label) in enumerate(es):
            if a==node and suffix[b]:heapq.heappush(heap,(p+(i,),b))
    seq=sorted({tuple(es[i][2] for i in p if es[i][2] is not None) for p in paths});complete=total<=cap
    reason='CENSORED' if not complete else 'NO_PATH' if not total else 'SEQUENCE_AMBIGUITY' if len(seq)>1 else 'PARTITION_AMBIGUITY' if total>1 else 'BLANK' if not seq[0] else 'UNIQUE_ROUTE'
    return dict(status='COMPLETE' if complete else 'CENSORED',ordered_edges=[list(e) for e in es],suffix_route_counts=suffix,exact_route_count=total,retained_routes=paths,retained_sequences=[list(s) for s in seq],retained_sequences_exhaustive=complete,accepted_sequence=list(seq[0]) if reason=='UNIQUE_ROUTE' else None,refused=reason!='UNIQUE_ROUTE',reason=reason)
