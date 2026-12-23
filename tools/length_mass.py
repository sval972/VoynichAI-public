"""R. Exact signed mass on masked graphs. No native decisions."""
from pathlib import Path
import sys,itertools,math
from fractions import Fraction as F
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import length_stock as f
def cells(R,E):
    groups=defaultdict(lambda:defaultdict(list))
    for x,y in E:
        k=f.cell(R[x[0]],x[1]);assert k==f.cell(R[y[0]],y[1])
        groups[k[-1]][k[:-1]].append((x,y))
    return groups
def weights(G):
    for g in G.values():
        for pairs in g.values():
            w=F(1,len(G)*len(g)*len(pairs))
            for a,b in pairs:yield a,b,w
def coef(G):
    c=Counter()
    for a,b,w in weights(G):c[a]+=w;c[b]-=w
    assert sum(c.values())==0
    return c
def upper(z):return sum(v for v in z if v>0)
def change(C,D):return upper(D[t]-C[t] for t in set(C)|set(D))
def imbalance(G,R):
    out={}
    for name,fun in [('letters',lambda m,c:m),('left',lambda m,c:c),('right',lambda m,c:m-c),('relative',lambda m,c:F(c,m))]:
        a,b=Counter(),Counter()
        for x,y,w in weights(G):
            for t,H in ((x,a),(y,b)):H[fun(R[t[0]]['m'],t[1])]+=w
        def stats(H):
            assert sum(H.values())==1
            u=sum(k*v for k,v in H.items())
            return u,sum((k-u)**2*v for k,v in H.items())
        m,v=stats(a);n,w=stats(b);keys=a.keys()&b.keys()
        out[name]=dict(means=[float(m),float(n)],sdiff=float(m-n)/math.sqrt((v+w)/2) if v+w else None,
            overlapping_values=len(keys),mass_on_common=[float(sum(H[k] for k in keys)) for H in [a,b]],
            overlap=float(sum(min(a[k],b[k]) for k in keys)))
    return out
def record(n):return [str(n),float(n)]
def unit(t,R,k):return f.meta(R,t)[k]
def loss(E,R,C,G,k):
    by=Counter()
    for t,v in C.items():by[unit(t,R,k)]+=abs(v)
    tab={}
    for u in sorted(by):
        V=[(a,b) for a,b in E if unit(a,R,k)!=u and unit(b,R,k)!=u]
        H=cells(R,V);B=coef(H)
        tab[u]=dict(pairs=len(V),lost_classes=len(G)-len(H),lost_cells=sum(map(len,G.values()))-sum(map(len,H.values())),
            max_abs=record(upper(B.values())),flip=record(by[u]),delta=record(change(C,B)) if H else None)
    return tab
def result(R,E):
    G=cells(R,E);C=coef(G)
    def metric(k):
        a=Counter()
        for t,v in C.items():a[unit(t,R,k)]+=abs(v)
        return dict(maximum=record(max(a.values())),effective=float(sum(a.values())**2/sum(x*x for x in a.values())))
    return dict(positive=record(upper(C.values())),negative=record(-upper(C.values())),zeros=sum(x==0 for x in C.values()),
        mass={k:metric(k) for k in ('site','row','sheet','gathering')},balance=imbalance(G,R),
        delete={k:loss(E,R,C,G,k) for k in ('sheet','gathering')})
def fixture():
    # a,b,c are repeated sites, d same row as a, e,f disconnected
    a,b,c,d,e,h=[(i,t) for i,t in [(0,4),(1,4),(2,4),(0,5),(3,4),(4,4)]]
    G={0:{0:[(a,b),(a,c),(b,c)],1:[(e,h)]},1:{0:[(d,(2,5))]}}
    C=coef(G)
    assert C[b]==0
    def direct(G,T):
        return sum(sum(F(sum((x in T)-(y in T) for x,y in pairs),len(pairs)) for pairs in g.values())/len(g) for g in G.values())/len(G)
    T=[{t for t,u in zip(C,z) if u} for z in itertools.product([0,1],repeat=len(C))]
    for z in T:assert direct(G,z)==sum(C[i] for i in z)
    assert max(direct(G,z) for z in T)==upper(C.values())
    for row in (0,1,2,3,4):
        S={i for i in C if i[0]==row}
        H={k:{j:[(x,y) for x,y in P if x not in S and y not in S] for j,P in g.items()} for k,g in G.items()}
        H={k:{j:P for j,P in g.items() if P} for k,g in H.items() if any(g.values())}
        assert max(abs(direct(G,z)-direct(G,z^S)) for z in T)==sum(abs(C[i]) for i in S)
        assert max(abs(direct(G,z)-direct(H,z)) for z in T)==change(C,coef(H))
    # one cell of 3 offers, one singleton
    assert F(2-1,4)>0 and (F(2,3)-1)/2<0
    assert len(['abcd','efgh','i'])>=3>len(['abcdefgh','i'])
def run():
    f.safe();fixture();P=f.read('frame');out={}
    for w in f.W:
        R=P[w]['rows'];E,_=f.offers(R);out[w]=result(R,E)
        r=out[w]
        print(w,r['positive'][1],r['zeros'],[(k,v['maximum'][1],v['effective']) for k,v in r['mass'].items()],r['balance'],flush=True)
        for k,z in r['delete'].items():print(k,max((v['delta'][1],u) for u,v in z.items()),z['q20']['delta'][1] if k=='gathering' else '',flush=True)
    if sys.argv[1:]==['write']:f.put('mass',out)
    else:assert sys.argv[1:]==['check'] and f.read('mass')==out
if __name__=='__main__':run()
