"""Numbered links. No inventory of individual spelling pairings is saved."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dl_leaves import *
def freq(X):
    c=Counter(X)
    return {x:F(a,len(X)) for x,a in c.items()}
def terms(v):
    a,b,c,d=v
    def dot(x,y):return sum((z*y[t] for t,z in x.items() if t in y),F())
    ab=dot(a,b);cd=dot(c,d);bc=dot(b,c);ad=dot(a,d)
    T=(ab+cd)/2-bc;D=T+(ad-bc)/2
    return [T,D,ab,cd,bc,ad]
def sign(V):
    Y=list(V);S={0:1}
    for v in Y:
        G=Counter(S)
        for k,c in S.items():G[k+v]+=c
        S=G
    return sum(c for k,c in S.items() if k<=0),2**len(Y)
def grouped(L,X):
    return {h:[avg(X[i][j] for i in J) for j in range(6)] for h,J in group(X,lambda i:bunch(L,i)).items()}
def overall(L,X):return list(map(avg,zip(*grouped(L,X).values())))
def assess(L,X):
    C=grouped(L,X);t,d=overall(L,X)[:2];n,m=sign(v[1] for v in C.values())
    omitted={}
    for h in set(C)|set.union(*(hs(L,i) for i in X)):
        Y={i:v for i,v in X.items() if h!=bunch(L,i) and h not in hs(L,i)}
        omitted[h]=avg(u[1] for u in grouped(L,Y).values())
    gates=[d>=F(1,1000),t>0,min(omitted.values())>0,20*n<=m]
    return dict(T=str(t),D=str(d),gates=gates,ok=all(gates),omit={h:str(v) for h,v in omitted.items()},sign=[n,m])
def slot_map(R,L):
    P={p:{} for n in L for p in pages(n)}
    for a,r in R.items():
        if r['p'] in P:
            assert not r['why']
            for i in r['ids']:P[r['p']][a,i]=r['rule']=='strict'
    return P
def control(L,I,P,j):
    stage={}
    for i in I:
        if i-1 in I:continue
        end=i+1
        while end in I:end+=1
        for n in range(i,end+1):
            for z,p in enumerate(pages(n)):
                stage[p]=.1+.8*(2*(n-i)+z)/(2*(end-i)+1)
    views={a:{w:{} for w in W} for a in ['null','plant','drift']}
    for p,b in stage.items():
        rng0=sd('B',j,p)
        V={w:{a:[] for a in views} for w in W}
        for pos in sorted(P['IT'][p].keys()|P['ZL'][p].keys()):
            x=rng0.randrange(32);y=32+int(p[1:-1]) if rng0.randrange(100)<35 else x
            z=x%16+16*(rng0.random()<b)
            for w in W:
                if pos in P[w][p]:
                    V[w]['null'].append(x);V[w]['plant'].append(y);V[w]['drift'].append(z)
        for a in views:
            for w in W:views[a][w][p]=freq(V[w][a])
    return {a:{w:{i:terms([Q[p] for p in link(i)]) for i in I} for w,Q in V.items()} for a,V in views.items()}
def control_books():
    L,I=data();R=read('exposure');P={w:slot_map(R[w],L) for w in W};books=defaultdict(list)
    for i in range(100):
        for a,V in control(L,I,P,i).items():
            Z={}
            for w,X in V.items():
                Z[w]=dict(assess(L,X),terms={k:list(map(str,v)) for k,v in X.items()})
            books[a].append(Z)
    G=calibration(books);save('booksB',books);save('gateB',G);print(G)
def sample(L,I,P,X,w,mode):
    V={}
    for p,slots in P[w].items():
        V[p]=[X[w][a][1][i] for (a,i),strict in slots.items() if (mode!='strict' or strict)
              and (mode!='common' or (a,i) in P[W[1-W.index(w)]][p])]
        if mode=='shape':V[p]=list(map(shape,V[p]))
    return V
def sensitivity(L,I,V,A):
    weight={i:F(1,len(A)*len([j for j in I if bunch(L,j)==bunch(L,i)])) for i in I}
    v={p:freq(x) for p,x in V.items()}
    contrib=Counter();single=[]
    for i in I:
        P=link(i);a,b,c,d=P
        for j,k,m in [(a,b,1),(c,d,1),(b,c,-3),(a,d,1)]:
            for t in v[j].keys()&v[k].keys():
                r=weight[i]*m/2
                contrib[t]+=r*v[j][t]*v[k][t]
                single.append(r/len(V[j])/len(V[k]))
    assert sum(contrib.values())==avg(r[1] for r in A.values())
    return dict(word=list(map(str,[min(contrib.values()),max(contrib.values())])),coincidence=list(map(str,[min(single),max(single)])),
       drop={i:str(overall(L,{j:terms([v[p] for p in link(j)]) for j in I if j!=i})[1]) for i in I})
def result(L,I,P,X,w):
    subsets={'full':I,'ten':[i for i in I if ok10(L,i)],'packed':pack(L,I)}
    for i in I:
        subsets.setdefault('same sheet' if len(hs(L,i))==1 else 'different sheets',[]).append(i)
        subsets.setdefault(L[i]['label']+'/'+L[i+1]['label'],[]).append(i)
    Z={};Y={}
    for mode in ['full','shape','strict','common']:
        V=sample(L,I,P,X,w,mode)
        R={i:terms([freq(V[p]) for p in link(i)]) for i in I if all(V[p] for p in link(i))}
        if mode=='full':
            assert set(R)==set(I)
            Z=assess(L,R);Z['sensitivity']=sensitivity(L,I,V,grouped(L,R))
            for k,J in subsets.items():Y[k]=[len(J)]+list(map(str,overall(L,{i:R[i] for i in J})))
            Z['group']={h:list(map(str,x)) for h,x in grouped(L,R).items()}
        else:Y[mode]=[len(R)]+list(map(str,overall(L,R))) if R else [0]
        Z['terms'+mode]={i:list(map(str,t)) for i,t in R.items()}
        Z['counts'+mode]={p:len(v) for p,v in V.items()}
    Z['subsets']=Y
    return Z
def measure():
    guard('preB');begin('measureB')
    R,X=project();L,I=data();P={w:slot_map(R[w],L) for w in W}
    from dl_checkB import audit
    out={}
    for w in W:
        Z=result(L,I,P,X,w);audit(L,I,P,X,w,Z)
        out[w]=Z
        print(w,float(F(Z['T'])),float(F(Z['D'])),Z['gates'],Z['sign'])
    save('outB',out);save('auditB',dict(ok=True))
def testB():
    def eval0(x):return terms([{0:F(i,10),1:1-F(i,10)} for i in x])[:2]
    assert eval0([8,8,2,2])==[F(36,100)]*2
    assert eval0([8,6,4,2])==[F(8,100),0]
    assert eval0([8,2,8,2])==eval0([5]*4)==[0,0]
    for r,v,u in itertools.product(range(4,7),range(4,7),range(-1,2)):
        t,d=eval0([r,v+u,r+2*u,v+3*u])
        assert d==F(4*(r-v)*u,100) and t==F(2*u*u+2*(r-v)*u,100)
    assert sign([1,-1,0])==(6,8)
if __name__=='__main__':
    safe();testB();cmd=sys.argv[1]
    if cmd!='test':
        guard('scope','intake','leafscope','lockB')
        if cmd=='cal':control_books()
        elif cmd=='real':measure()
        else:raise ValueError
