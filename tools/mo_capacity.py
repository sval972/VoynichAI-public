"""Masked capacity and admissible geometry proxies only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mo_rank import *
def packing(edges):
    # Maximum general matching via blossom contraction, with independently
    # checkable Tutte-Berge barrier from exposed-root alternating searches.
    V=sorted({x for e in edges for x in e});n=len(V)
    ix={v:i for i,v in enumerate(V)}
    G=[set() for _ in V]
    for u,v in edges:
        assert u!=v
        G[ix[u]].add(ix[v]);G[ix[v]].add(ix[u])
    M=[-1]*n
    def search(root):
        base=list(range(n));pred=[-1]*n
        q0=[root];even={root}
        def path(v):
            while True:
                yield base[v]
                if M[base[v]]<0:return
                v=pred[M[base[v]]]
        def mark(v,b,w):
            while base[v]!=b:
                blossom.update((base[v],base[M[v]]))
                pred[v]=w;w=M[v];v=pred[w]
        for v in q0:
            for u in sorted(G[v]):
                if base[v]==base[u] or u==M[v]:continue
                if u in even:
                    ancestors=set(path(v));b=next(z for z in path(u) if z in ancestors)
                    blossom=set()
                    mark(v,b,u);mark(u,b,v)
                    for j in range(n):
                        if base[j] in blossom:
                            base[j]=b
                            if j not in even:
                                q0.append(j);even.add(j)
                elif pred[u]<0:
                    pred[u]=v
                    if M[u]<0:
                        while u>=0:
                            t=pred[u];w=M[t]
                            M[t]=u;M[u]=t;u=w
                        return set()
                    q0.append(M[u]);even.add(M[u])
        return even
    for i in range(n):
        if M[i]<0:search(i)
    D=set()
    for i in range(n):
        if M[i]<0:D.update(search(i))
    A={x for d in D for x in G[d]}-D
    mat=[(V[i],V[j]) for i,j in enumerate(M) if i<j]
    assert all(M[j]==i and j in G[i] for i,j in enumerate(M) if j>=0)
    reach=set(range(n))-A;odd=0
    while reach:
        cluster=[reach.pop()]
        for i in cluster:
            for j in G[i]&reach:reach.remove(j);cluster.append(j)
        odd+=len(cluster)%2
    upper=(n+len(A)-odd)//2
    assert len(mat)==upper
    return dict(n=n,matching=mat,size=upper,removed=sorted(V[i] for i in A),odd=odd)
def check_pack(E,rec):
    V=set(sum(([i,j] for i,j in E),[]));A=set(rec['removed'])
    U=V-A;assert A<=V
    m=rec['matching'];G={tuple(sorted(e)) for e in E}
    assert len(set(x for e in m for x in e))==2*len(m) and all(tuple(sorted(e)) in G for e in m)
    sets={x:{x} for x in U}
    for i,j in G:
        if {i,j}<=U:
            new=sets[i]|sets[j]
            for t in new:sets[t]=new
    odd=sum(len(c)%2 for c in set(map(frozenset,sets.values())))
    assert 2*len(m)==len(V)+len(A)-odd and odd==rec['odd']
def geometry():
    # Original producer prefiltered development only. Check historical blob and current grants again.
    g,d=s.scope()
    source=s.ROOT/'results/preparation/gallows_layout_only/geometry.json'
    assert source.resolve()==source
    b=source.read_bytes()
    assert hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()=='c9b1c9b008648c4cdc1a7a281378421473ba3261'
    data=json.loads(b,object_pairs_hook=s.roster.unique)
    assert set(data)<=set(d) and all(d[p][0] in g and d[p][1]==g[d[p][0]] for p in data)
    out={}
    for p,pg in data.items():
        assert pg['section'] in ('H','S')
        for w in pg['windows']:
            addr=p,w['line']
            assert addr not in out and w['role']==('top' if w['line']==1 else 'mid')
            out[addr]=[w['red']==1,bool(w['gap']),w['line']==1,w['evidence']=='ambiguous',w['red']>1]
    return len(data),out
def proxy(M,X):
    a={key(r)[:2] for r in M}
    groups={k:{z for z in a&X.keys() if X[z][j]} for j,k in enumerate(['red','gap','top','ambiguous','multiple_red'])}
    groups['union']=set.union(*(groups[k] for k in ('red','gap','top')))
    groups['unobserved']=a-X.keys()
    groups['ordinary']=a-groups['unobserved']-groups['union']-groups['ambiguous']
    S=flatten(M);E=edges(M);output={}
    for name,Z in groups.items():
        rows={i for i,r in enumerate(M) if key(r)[:2] in Z}
        Y=[e for e in E if all(S[i]['row'] in rows for i in e)]
        assert sorted(Y)==sorted(edges(M,valid=lambda r:key(r)[:2] in Z))
        H={M[i]['h'] for i in rows}
        output[name]=dict(marked=[len(rows),len(H),len(set(map(q,H)))],pairs=counts(M,Y))
    return output
def testcap():
    for g in [[],[(1,2),(2,3),(3,1)],[(1,2),(1,3),(3,4),(3,5),(4,5)]]:
        check_pack(g,packing(g))
    for k in range(100):
        e=[(i,j) for i,j in itertools.combinations(range(12),2) if rng(k,i,j).random()<.25]
        check_pack(e,packing(e))
    # Conditional observation of decorative starts alone creates apparent concentration.
    assert sum(i for i,j in itertools.product(range(2),repeat=2) if i==1 or j==1)/3==2/3
if __name__=='__main__':
    safe();testcap()
    if sys.argv[1:]==['count']:
        check('scopeA');N,X=geometry()
        res={}
        for w,M in get('maskA').items():
            S=flatten(M);E=edges(M);z={}
            for k,L in [('site',E),('opening',[(S[i]['row'],S[j]['row']) for i,j in E])]:
                z[k]=packing(L);check_pack(L,z[k]);print(w,k,z[k]['size'])
            z['proxy']=proxy(M,X);print(N,z['proxy'])
            res[w]=z
        put('capacity',res)
    else:assert sys.argv[1:]==['test']
