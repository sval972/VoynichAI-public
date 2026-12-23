"""Fixed graph, signed weights, shared draws and diagnostic accounting."""
import sys,math
from pathlib import Path
from fractions import Fraction as F
from statistics import mean
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mo_rank import *
def graph(S,E):
    P=defaultdict(list);deg=Counter()
    for i,j in E:
        a,b=sorted([S[i]['h'],S[j]['h']]);assert a!=b and S[i]['line']==0 and S[j]['line']==1
        P[a,b].append((i,j))
    for e in P:deg.update(e)
    wt=Counter()
    for (a,b),L in P.items():
        z=(F(1,deg[a])+F(1,deg[b]))/(len(deg)*len(L))
        for i,j in L:wt[i]+=z;wt[j]-=z
    return wt
def law(S,E):
    ids={S[i]['h'] for e in E for i in e}
    X={'all':graph(S,E)}
    for k in sorted(ids|set(map(q,ids))):
        X[k]=graph(S,[e for e in E if all(k not in (S[i]['h'],q(S[i]['h'])) for i in e)])
    return X
def direct(S,E,Y):
    pairs=defaultdict(list)
    for i,j in E:pairs[frozenset([S[i]['h'],S[j]['h']])].append((Y[i],Y[j]))
    H=defaultdict(list)
    for pair,T in pairs.items():
        for h in pair:H[h].append([F(sum(v),len(v)) for v in zip(*T)])
    av=lambda v:list(map(mean,zip(*v)))
    T={h:av(v) for h,v in H.items()}
    return av(list(T.values())),T
def impact(y,w):
    return sum(v*y[i] for i,v in w.items())
def scale(w):
    d=math.lcm(*(v.denominator for v in w.values()))
    return d,{i:int(d*v) for i,v in w.items()}
def groups(M,S,w):
    z=defaultdict(list)
    for i in sorted(w):z[cell(S[i],M)].append(i)
    return list(z.values())
def moments(y,w,G):
    u=v=F(0)
    for L in G:
        n=len(L);m=sum(y[i] for i in L);a=mean(w[i] for i in L)
        u+=m*a
        if n>1:
            z=F(m*(n-m),n*(n-1))*sum((w[i]-a)**2 for i in L)
            assert z==F(m*(n-m),n**2*(n-1))*sum((w[i]-w[j])**2 for i,j in itertools.combinations(L,2))
            v+=z
    assert u==sum(w[i]*F(sum(y[j] for j in L),len(L)) for L in G for i in L)
    return [float(u),float(v)]
def evaluate(y,X,G,seed,N):
    d,w=scale(X['all']);z=impact(y,w)
    R=rng('shuffle',*seed);s=[]
    for _ in range(N):
        a=y.copy()
        for L in G:
            b=[y[i] for i in L];R.shuffle(b)
            for i,v in zip(L,b):a[i]=v
        s.append(impact(a,w))
    tail=1+sum(v>=z for v in s)
    V={k:impact(y,u) for k,u in X.items()}
    assert z==V['all']*d
    gates=[z*10>=d,min(V.values())>0,20*tail<=N+1]
    return dict(gain=float(V['all']),gates=gates,ok=all(gates),tail=tail,ties=s.count(z),omits={k:float(v) for k,v in V.items()},
                disruptions=[v/d for v in s])
def draw(M,S,r,t):
    y=[]
    for a in S:
        u=M[a['row']];k=key(u)
        e=sum(rng('effect',r,x).choice([-4,4]) for x in (u['h'],k))
        head=a['rank']<=u['totals'][0]
        chance=10+20*(a['rank']<=4)+e*(t!=0)+35*(t==2 and a['line']==0 or t==3 and head)
        y.append(int(rng('position',r,k,a['line'],a['seg'],a['offset']).randrange(100)<min(100,max(0,chance))))
    return y
def calibrate(M,w):
    S=flatten(M);X=law(S,edges(M));G=groups(M,S,X['all'])
    out=[]
    for r in range(40):
        assert draw(M,S,r,2)==draw(M,S,r,3)
        out.append([evaluate(draw(M,S,r,t),X,G,(w,r),99) for t in range(3)])
    return out
def gate(c):
    results={}
    for tag in [*W,'joint']:
        arr=[]
        for t in range(3):
            V=[[c[w][j][t] for w in (W if tag=='joint' else [tag])] for j in range(40)]
            arr.append([sum(all(r['ok'] for r in u) for u in V),*[sum(not all(r['gates'][i] for r in u) for u in V) for i in range(3)]])
        results[tag]=arr+[arr[2]]
    return dict(counts=results,pass_cal=all(x[0][0]<=2 and x[1][0]<=2 and x[2][0]>=32 for x in results.values()))
def attacks(S,y,W0):
    out={}
    for name in ['site','row','h']:
        Z=defaultdict(list)
        for i,v in W0.items():
            if bool(y[i])==(v>0):Z[i if name=='site' else S[i][name]].append(i)
        L=sorted(Z.values(),key=lambda ids:-sum(abs(W0[j]) for j in ids))
        for k,fn in [('positive',lambda d:d>0),('size',lambda d:10*d>=1)]:
            a=y.copy();d=impact(y,W0);idx=[]
            for u in L:
                if not fn(d):break
                idx.append(u)
                for i in u:a[i]=1-a[i];d-=abs(W0[i])
            assert not fn(d) and d==impact(a,W0)
            out[name+'_'+k]=[len(idx),idx,float(d)]
    return out
def summary(M,A,w,other):
    S=flatten(M);E=edges(M);X=law(S,E);wt=X['all'];G=groups(M,S,wt)
    assert len(S)==len(A)
    y=[int(c in 'pf') for c,b in A]
    R=evaluate(y,X,G,(w,'real'),999)
    p,H=direct(S,E,y);assert p[0]-p[1]==impact(y,wt)
    vals=[float(a-b) for a,b in H.values()];r=rng('bootstrap',w)
    boot=sorted(mean(r.choices(vals,k=len(vals))) for _ in range(2000))
    U={key(x):x for x in other};shared=lambda u:key(u) in U and u['totals']==U[key(u)]['totals']
    slots={(key(u),a['line'],a['rank']):a for u in other for a in u['sites']}
    common={i:slots.get((key(M[a['row']]),a['line'],a['rank'])) for i,a in enumerate(S) if shared(M[a['row']])}
    common={i:t for i,t in common.items() if t}
    def diag(L,Y=y):
        if not L:return None
        val,_=direct(S,L,Y)
        assert impact(Y,graph(S,L))==val[0]-val[1]
        return [counts(M,L),*map(float,val),float(val[0]-val[1])]
    D0={k:diag(edges(M,k)) for k in ('short','total','fulltotal','char','word','merged')}
    D0.update(prior=diag(edges(M,valid=lambda u:u['prev'])),certain=diag(edges(M,valid=lambda u:not any(u['doubt']))),
        shared=diag(edges(M,valid=shared)),common=diag(edges(M,keep=common.__contains__)),
        strict_joint=diag(edges(M,valid=lambda u:u['prev'] and not any(u['doubt']) and shared(u),keep=common.__contains__)))
    for t in ('p','f','k','t'):D0[t]=diag(E,[int(a==t) for a,b in A])
    for a in (False,True):D0['enclosed'+str(a)]=diag(edges(M,keep=lambda i:A[i][1]==a))
    for a in sorted({S[i]['offset'] for i in wt}):D0['offset'+str(a)]=diag([e for e in E if S[e[0]]['offset']==a])
    return dict(R,rates=list(map(float,p)),weights={str(i):str(v) for i,v in wt.items()},ess=[float(1/sum(v*v for v in wt.values() if (v>0)==b)) for b in [True,False]],
        bootstrap=[boot[49],boot[1949]],sheet=vals,moments=moments(y,wt,G),diag=D0,matched=[sum(map(shared,M)),len(common),
        sum(S[i]['offset']!=a['offset'] for i,a in common.items()),sum(S[i]['width']!=a['width'] for i,a in common.items())],
        flips=attacks(S,y,wt),forms=A)
def test_model():
    S=[dict(h=c,line=0) for c in 'AABBCCDD']
    E=[(0,2),(0,3),(1,4),(5,7)]
    S.append(dict(h='B',line=0));E.insert(2,(8,4))
    for i,j in E:S[j]['line']=1
    w=graph(S,E);assert w[0]==F(1,4) and w[4]==-F(10,24) and w[5]==F(1,3)
    assert moments([1,0,0],dict(enumerate([F(1,2),F(1,2),F(-1)])),[[0,1,2]])==[0,.5]
    # Whole word wrapping. Both target words remain strictly interior.
    def wrap(widths,n):
        a=[[]];v=0
        for i,l in enumerate(widths):
            if v+l>n:a.append([]);v=0
            a[-1].append(i);v+=l
        return a
    cells=[[],[]]
    for pref,l in itertools.product(([1,1,2,2],[3,3,2,3]),[2,3]):
        for i,T in enumerate(wrap(pref+[l]+[2]*11,10)[:2]):
            if 4 in T[1:-1]:cells[i].append(l)
    assert cells==[[2],[2,3]]
    for j,cut,new,first in [(3,5,2,True),(5,3,7,False)]:
        assert (j<cut)==first and (j<new)!=first
        for k in (cut,new):assert j in [*range(1,k-1),*range(k+1,9)]
if __name__=='__main__':
    safe();test_model();cmd=sys.argv[1]
    if cmd!='test':
        check('lockA');check('scopeA');B=get('maskA')
        if cmd=='cal':
            for w in W:
                if not (D/('calA'+w+'.json')).exists():put('calA'+w,calibrate(B[w],w))
            t=gate({w:get('calA'+w) for w in W});put('gateA',t);print(t)
        elif cmd=='measure':
            check('preA');start('measureA')
            T,L,A=collect(frame,True)
            assert T==B and L==get('exposureA')
            put('outA',{w:summary(B[w],A[w],w,B[W[1-j]]) for j,w in enumerate(W)})
        else:raise ValueError
