"""I/J. No spaces. Pairs (i,j) index the two exact links ending and starting at vertex (i,j)."""
from itertools import product
from functools import lru_cache

def placements(long,short):
    # all zero-based deletions in long restoring short
    assert len(long)==len(short)+1
    k=0
    while k<len(short) and long[k]==short[k]:k+=1
    t=len(short)
    while t and long[t]==short[t-1]:t-=1
    return list(range(t,k+1))

def blocks(n,p):
    # n is length after deleting at index p
    return {(j+(j>p),j) for j in range(1,n) if j!=p}

def compact(long,short):
    positions=placements(long,short)
    if not positions:return None
    n=len(short)
    lo,hi=positions[0],positions[-1]
    sizes={max(0,n-1)-int(0<p<n) for p in positions}
    common=max(0,lo-1)+max(0,n-hi-1)
    return len(positions),common,min(sizes)-common,max(sizes)-common

def graph(x,y,cost=1):
    assert cost in (1,2)
    n,m=len(x),len(y)
    start=(0,0);end=(n,m)
    nodes=list(product(range(n+1),range(m+1)))
    d={start:0};pre={start:1};edges={}
    for i,j in nodes[1:]:
        u=i,j
        op=[]
        if i:op.append(((i-1,j),1))
        if j:op.append(((i,j-1),1))
        if i*j:op.append(((i-1,j-1),0 if x[i-1]==y[j-1] else cost))
        d[u]=min(d[v]+p for v,p in op)
        edges[u]={v for v,p in op if d[v]+p==d[u]}
        pre[u]=sum(pre[v] for v in edges[u])
    post=dict.fromkeys(nodes,0)
    post[end]=1
    for u in reversed(nodes[1:]):
        for v in edges[u]:post[v]+=post[u]
    ways=pre[end]
    assert ways==post[start]
    def exact(i,j):
        return 0<=i<n and 0<=j<m and x[i]==y[j] and (i,j) in edges[i+1,j+1]
    counts=[{}, {}, {}]
    for i,j in nodes:
        if exact(i,j):counts[0][i,j]=pre[i,j]*post[i+1,j+1]
        if 0<i<n and 0<j<m:
            counts[1][i,j]=pre[i,j]*post[i,j]
            if exact(i-1,j-1) and exact(i,j):counts[2][i,j]=pre[i-1,j-1]*post[i+1,j+1]
    return d[end],ways,tuple(({k for k,v in c.items() if v},{k for k,v in c.items() if v==ways}) for c in counts)

def oracle(x,y,cost):
    # Materialize paths on tiny strings only, including distinct paths with the same exact links.
    @lru_cache(None)
    def visit(i,j):
        if i==len(x) and j==len(y):return [(0,((i,j),))]
        choices=[]
        for a,b in [(0,1),(1,0),(1,1)]:
            if i+a>len(x) or j+b>len(y):continue
            price=1 if a*b==0 else cost*(x[i]!=y[j])
            choices.extend((price+c,((i,j),)+rest) for c,rest in visit(i+a,j+b))
        best=min(c for c,p in choices)
        return [(c,p) for c,p in choices if c==best]
    paths=visit(0,0)
    groups=[[],[],[]]
    for _,p in paths:
        links={(i,j) for (i,j),(a,b) in zip(p,p[1:]) if a-i==b-j==1 and x[i]==y[j]}
        groups[0].append(links)
        groups[1].append({(i,j) for i,j in p if 0<i<len(x) and 0<j<len(y)})
        groups[2].append({(i,j) for i,j in links if (i-1,j-1) in links})
    return (paths[0][0],len(paths),tuple((set.union(*z),set.intersection(*z)) for z in groups)),[len(set(map(frozenset,z))) for z in groups]

def check():
    strings=[''.join(x) for n in range(5) for x in product('ab',repeat=n)]
    for x,y in product(strings,repeat=2):
        for cost in [1,2]:
            res=graph(x,y,cost)
            assert res==oracle(x,y,cost)[0]
            for swapped in [False,True]:
                t=graph(y,x,cost) if swapped else graph(x[::-1],y[::-1],cost)
                assert res[:2]==t[:2]
                for k in range(3):
                    for v,w in zip(res[2][k],t[2][k]):
                        assert w=={(j,i) if swapped else (len(x)-i-int(k==0),len(y)-j-int(k==0)) for i,j in v}
            if len(x)==len(y)+1:
                a=placements(x,y)
                assert a==[p for p in range(len(x)) if x[:p]+x[p+1:]==y]
                if a:
                    u,v=res[2][2]
                    sets=[blocks(len(y),p) for p in a]
                    assert res[:2]==(1,len(a)) and (u,v)==(set.union(*sets),set.intersection(*sets))
                    assert compact(x,y)==(len(a),len(v),min(map(len,sets))-len(v),max(map(len,sets))-len(v))
    assert graph('a'*129,'a'*128)[1:]==(129,graph('a'*129,'a'*128,2)[2])
    assert compact('a'*129,'a'*128)==(129,0,126,127)
    print('1922 tiny comparisons with reversal and swap, long repeat passed')
    for x,y in [('baac','bac'),('abcd','acd'),('abc','ab'),('ababa','aba'),('abcd','axyd'),('aba','aca'),('ab','ba')]:
        for c in [1,2]:
            (d,t,z),a=oracle(x,y,c)
            assert (d,t,z)==graph(x,y,c)
            print(x,y,c,d,t,a,[(len(u),len(v)) for u,v in z])
if __name__=='__main__':check()
