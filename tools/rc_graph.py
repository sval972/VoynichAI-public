"""Exact general-graph certificates and a checked row cover. No corpus reader."""
from collections import Counter,defaultdict,deque
from itertools import combinations
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import same_word_capacity as old
import rc_frame as f
def blossom(n,E):
    g=[[] for _ in range(n)]
    for a,b in sorted(E):
        g[a].append(b);g[b].append(a)
    M=[-1]*n
    def augment(root):
        base=list(range(n))
        parent=[-1]*n
        seen=[False]*n
        seen[root]=True
        todo=deque([root])
        def ancestors(x):
            while True:
                x=base[x]
                yield x
                if M[x]<0:break
                x=parent[M[x]]
                assert x>=0
        def mark(x,y,h):
            while base[x]!=h:
                ring[base[x]]=ring[base[M[x]]]=True
                parent[x]=y
                y=M[x];x=parent[y]
        while todo:
            x=todo.popleft()
            for y in g[x]:
                if base[x]==base[y] or M[x]==y:continue
                if root==y or M[y]>=0 and parent[M[y]]>=0:
                    a=set(ancestors(x))
                    h=next(k for k in ancestors(y) if k in a)
                    ring=[False]*n
                    mark(x,y,h);mark(y,x,h)
                    for i in range(n):
                        if ring[base[i]]:
                            base[i]=h
                            if not seen[i]:
                                seen[i]=True;todo.append(i)
                elif parent[y]==-1:
                    parent[y]=x
                    if M[y]==-1:
                        t=y
                        while t!=-1:
                            u=parent[t];assert u!=-1
                            nxt=M[u];M[u]=t;M[t]=u
                            t=nxt
                        return
                    seen[M[y]]=True;todo.append(M[y])
    for i in range(n):
        if M[i]<0:augment(i)
    assert all(j==-1 or M[j]==i for i,j in enumerate(M))
    return [(i,j) for i,j in enumerate(M) if i<j]
def components(n,E,T):
    g=defaultdict(set)
    for i,j in E:
        if i not in T and j not in T:g[i].add(j);g[j].add(i)
    rem=set(range(n))-T
    while rem:
        t=[rem.pop()]
        for i in t:
            t.extend(sorted(rem&g[i]))
            rem-=g[i]
        yield set(t)
def maximum(edges):
    V=sorted({v for e in edges for v in e})
    ix={v:i for i,v in enumerate(V)}
    E={tuple(sorted([ix[i],ix[j]])) for i,j in edges}
    n=len(V)
    M=blossom(n,E)
    assert len({v for e in M for v in e})==2*len(M) and set(M)<=E
    def cap(T):
        return len(T)+sum(len(c)//2 for c in components(n,E,T))
    T=set()
    if cap(T)>len(M):
        for c in components(n,E,set()):
            sub={e for e in E if e[0] in c}
            k=sum(i in c for i,j in M)
            if k<len(c)//2:
                idx={j:i for i,j in enumerate(sorted(c))}
                e2={(idx[a],idx[b]) for a,b in sub}
                D={i for i in c if old.matching(len(c),{e for e in e2 if idx[i] not in e})[1]==k}
                T.update({x for e in sub if D.intersection(e) for x in e}-D)
    assert cap(T)==len(M)
    return dict(edges=len(E),vertices=n,match=[[V[i],V[j]] for i,j in M],barrier=[V[i] for i in sorted(T)],n=len(M))
def cover(E):
    # Isolated leaf reduction is exact. At a branching cap, retain safe lower/upper bounds.
    left=[20000]
    def solve(H):
        left[0]-=1
        a=set()
        while H:
            d=Counter(v for e in H for v in e)
            x=min(d,key=lambda v:(d[v],v))
            if d[x]!=1:break
            y=next(z for e in H if x in e for z in e if z!=x)
            a.add(y)
            H={e for e in H if y not in e}
        if not H:return len(a),a
        x=max(d,key=lambda v:(d[v],v))
        N={z for e in H if x in e for z in e if z!=x}
        if left[0]<=0:return len(a),a|set(d)
        lower,keep=solve({e for e in H if x not in e})
        b,k=solve({e for e in H if not N.intersection(e)})
        return len(a)+min(1+lower,len(N)+b),a|min((keep|{x},k|N),key=len)
    l,A=solve(set(E))
    assert all(A.intersection(e) for e in E)
    return l,sorted(A)
def graph(S,E,field):
    raw={}
    for s,pairs in E.items():
        for i,j in pairs:
            assert S[i].s==S[j].s==s and S[i].h!=S[j].h and S[i].y==1 and S[j].y==0
            k=tuple(sorted([getattr(S[i],field),getattr(S[j],field)]))
            raw.setdefault(k,[i,j])
    z=maximum(raw)
    z['sites']=[raw[tuple(e)] for e in z['match']]
    return z,raw
def certify(S,E):
    L,raw=graph(S,E,'line')
    H,_=graph(S,E,'h')
    lower,rows=cover(raw)
    return dict(line=L,sheet=H,row_cover=[max(L['n'],lower),len(rows),rows])
def site_capacity(S,E):
    total=0;selected=[]
    for s,L in E.items():
        u,v=map(set,zip(*L))
        t=min(len(u),len(v),len(u)+len(v)-max(Counter(S[i].h for i in u|v).values()))
        # Bipartite augmenting paths independent of the sheet-count formula.
        right={}
        def place(i,seen):
            for j in sorted(v):
                if S[j].h==S[i].h or j in seen:continue
                seen.add(j)
                if j not in right or place(right[j],seen):
                    right[j]=i;return True
            return False
        for i in sorted(u):place(i,set())
        assert t==len(right) and all((i,j) in L for j,i in right.items())
        total+=t;selected.extend([[i,j] for j,i in right.items()])
    assert len({i for e in selected for i in e})==total*2
    return [total,selected]
def floor(S,B,Y):
    def one(ids):
        a=Counter(Y[i] for i in ids if Y[i]!=-1)
        return a[0]+a[1],min(a[0],a[1])
    out={}
    for mode in ('all','repeated_frame','repeated_available'):
        t=[(s,one(t)) for s,t in B.items() if mode=='all' or len({S[i].h for i in t if mode=='repeated_frame' or Y[i]!=-1})>=2]
        out[mode]=[sum(n for s,(n,d) in t),sum(d for s,(n,d) in t),sum(d>0 for s,(n,d) in t)]
    return out
def fixed(S,B,Z):
    I=[x.y for x in S]
    common=[i if b!=-1 else -1 for i,b in zip(I,Z)]
    joint=[i if i==b else -1 for i,b in zip(I,Z)]
    results={k:floor(S,B,v) for k,v in [('IT',I),('IT_available',common),('ZL',Z),('joint',joint)]}
    E=f.edges(S,B,joint)
    def conflict(i,j):return joint[i]==1 and joint[j]==0 and S[i].h!=S[j].h
    assert all(conflict(i,j) for L in E.values() for i,j in L)
    def restrict(fn):
        t=f.restrict(E,lambda i,j:fn(S[i],S[j]))
        return [len(t),sum(map(len,t.values()))]
    results.update(cross=restrict(lambda x,y:True),different_q=restrict(lambda x,y:x.q!=y.q),
        equal_mask=restrict(lambda x,y:x.mask==y.mask),both=restrict(lambda x,y:x.q!=y.q and x.mask==y.mask))
    results['survival']={s:[len(L),sum(S[i].q!=S[j].q for i,j in L),sum(S[i].mask==S[j].mask for i,j in L),
                      sum(S[i].mask==S[j].mask and S[i].q!=S[j].q for i,j in L)] for s,L in E.items()}
    results['certificate']=certify(S,E)
    results['site']=site_capacity(S,E)
    # Independent grouping and deletion audit, including conflicts confined to a sheet.
    counts=defaultdict(Counter)
    for k,y in enumerate(joint):
        if y!=-1:counts[S[k].s][y]+=1
    assert sum(min(t[0],t[1]) for t in counts.values())==results['joint']['all'][1]
    for attr in ('h','q'):
        losses={}
        for k in sorted({getattr(x,attr) for x in S}):
            drop=defaultdict(Counter)
            for i,x in enumerate(S):
                if getattr(x,attr)==k and joint[i]!=-1:drop[x.s][joint[i]]+=1
            losses[k]=[len(E)-restrict(lambda a,b:k not in (getattr(a,attr),getattr(b,attr)))[0],
                sum(min(counts[s][0],counts[s][1])-min(counts[s][0]-v[0],counts[s][1]-v[1]) for s,v in drop.items())]
        results['loss_'+attr]=losses
    return results
