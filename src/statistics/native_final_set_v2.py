"""Exact independence polynomial and fixed-size subsets, E084 computational repair."""
from functools import lru_cache
from src.statistics.native_final_set import constraint_graph,capacity

def solve_graph(g,node_cap=2000000):
    eligible=g['eligible'];adj={i:0 for i in eligible}
    for i,j,_ in g['edges']:
        if i in adj and j in adj:adj[i]|=1<<j;adj[j]|=1<<i
    states=0
    def vertices(mask):
        while mask:
            low=mask&-mask;yield low.bit_length()-1;mask-=low
    @lru_cache(None)
    def poly(mask):
        nonlocal states
        states+=1
        if states>node_cap:raise RuntimeError('Recurrence cap exceeded')
        if not mask:return (1,)
        # Factor one connected component when the graph separates.
        seed=mask&-mask;component=seed;front=seed
        while front:
            nxt=0
            for i in vertices(front):nxt|=adj[i]&mask
            front=nxt&~component;component|=front
        if component!=mask:
            a=poly(component);b=poly(mask^component);out=[0]*(len(a)+len(b)-1)
            for i,x in enumerate(a):
                for j,y in enumerate(b):out[i+j]+=x*y
            return tuple(out)
        pivot=max(vertices(mask),key=lambda i:((adj[i]&mask).bit_count(),-i));without=mask&~(1<<pivot);a=poly(without);b=poly(without&~adj[pivot]);out=list(a)+[0]*max(0,len(b)+1-len(a))
        for j,n in enumerate(b):out[j+1]+=n
        return tuple(out)
    mask=sum(1<<i for i in eligible);p=poly(mask);alpha=len(p)-1;maximum=[];remaining=mask;need=alpha
    while need:
        for i in vertices(remaining):
            candidate=remaining&~((1<<(i+1))-1)&~adj[i]
            if len(poly(candidate))-1>=need-1:maximum.append(i);remaining=candidate;need-=1;break
        else:raise AssertionError('Maximum reconstruction')
    five=[];five_states=0
    def visit(chosen,available):
        nonlocal five_states
        five_states+=1
        if five_states>node_cap:raise RuntimeError('Five-set cap exceeded')
        if len(chosen)==5:five.append(chosen);return
        if len(chosen)+len(available)<5:return
        for pos,i in enumerate(available):visit(chosen+[i],[j for j in available[pos+1:] if not adj[i]&(1<<j)])
    visit([],eligible)
    assert len(five)==(p[5] if len(p)>5 else 0)
    return dict(alpha=alpha,first_maximum=maximum,maximum_count=p[-1],five_sets=five,sets_by_size={str(k):n for k,n in enumerate(p)},recurrence_states=states,five_states=five_states)
