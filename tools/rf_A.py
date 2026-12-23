"""Recorded opening and literal frame contrast."""
import sys,bisect
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rf_frame import *
def flips(v):
    # Distinct signs, including zero-valued units, counted with multiplicity.
    d=math.lcm(*(x.denominator for x in v))
    a=[int(x*d) for x in v]
    def sums(x):
        L=[0]
        for z in x:L.extend([k+z for k in L])
        return sorted(L)
    n=len(a)//2
    R=sums(a[n:])
    return [sum(bisect.bisect_right(R,-x) for x in sums(a[:n])),2**len(a)]
def weights(M,B):
    O=group(B,lambda t:t[0]);H=group(O,lambda o:M[o]['h'])
    out={}
    for h,ids in H.items():
        for o in ids:
            for k in O[o]:
                for sign,L in zip((1,-1),B[k]):
                    for i in L:out[i]=F(sign,len(H)*len(ids)*len(O[o])*len(L))
    return out
def dot(W,y):return sum(v for i,v in W.items() if y[i]) or F(0)
def omit(M,B,opening=False):
    H={M[o]['h'] for o,a in B}
    for tag,U in [('sheet',H),('gathering',set(map(q,H))),('frame',{a for o,a in B}),('opening',{o for o,a in B} if opening else set())]:
        for k in sorted(U):
            yield tag+' '+str(k),{(o,a):t for (o,a),t in B.items() if k!={'sheet':M[o]['h'],'gathering':q(M[o]['h']),'frame':a,'opening':o}[tag]}
def prepare(M,B,opening=False):
    return weights(M,B),{k:weights(M,v) for k,v in omit(M,B,opening)}
def evalA(S,y,P):
    w,X=P
    H=Counter();Q=Counter()
    for i,z in w.items():H[S[i]['h']]+=z*y[i]
    for h,v in H.items():Q[q(h)]+=v
    a,b=flips(list(H.values()));v=dot(w,y)
    C={k:float(dot(T,y)) if T else None for k,T in X.items()}
    ok=[v>=F(1,10)]+[all(x!=None and x>0 for k,x in C.items() if k.startswith(t+' ')) for t in ('sheet','gathering','frame')]+[20*a<=b]
    return dict(gain=float(v),gates=ok,ok=all(ok),sheet_flip=[a,b],gathering_flip=flips(list(Q.values())),omit=C,
           rates=[float(sum(z*y[i] for i,z in w.items() if z>0)),float(-sum(z*y[i] for i,z in w.items() if z<0))])
def draws(M,S,B,j,c):
    Y=[None]*len(S)
    for (o,a),T in B.items():
        u=M[o];z=key(u)
        p=20+rng('RF',j,u['h']).choice([-8,8])+rng('RF',j,'frame',a).choice([-7,7])
        shared=rng('RF',j,'repeat',z,a).randrange(100)<p
        for l,L in enumerate(T):
            for i in L:
                site=(z,l,S[i]['seg'])
                y=rng('RF',j,'site',site).randrange(100)<p+45*(c==2 and l==0)
                if c==1 and rng('RF',j,'copy',site).randrange(5):y=shared
                Y[i]=int(y)
    return Y
def calibrate(M):
    S=flatten(M);B=blocks(S);P=prepare(M,B)
    return [[evalA(S,draws(M,S,B,j,c),P) for c in range(3)] for j in range(40)]
def cross(S,y,rank=False,different=False):
    V=group([i for i,x in enumerate(S) if x['j']<2],lambda i:(*S[i]['strata'],S[i]['frame'],S[i]['rank'] if rank else 0))
    totals=[];all0=[];included=set();outside=Counter()
    for k,L in V.items():
        def id0(i):return q(S[i]['h']) if different else S[i]['h']
        def mul(V):
            a,b=[[y[i] for i in V if S[i]['j']==j] for j in (0,1)]
            return len(a)*len(b),sum(a)*len(b),sum(b)*len(a)
        parts=[mul(v) for v in group(L,id0).values()]
        n,a,b=[x-sum(t) for x,t in zip(mul(L),zip(*parts))]
        pairs=[(i,j) for i in L if S[i]['j']==0 for j in L if S[j]['j']==1 and id0(i)!=id0(j)]
        assert (n,a,b)==(len(pairs),sum(y[i] for i,j in pairs),sum(y[j] for i,j in pairs))
        if n:
            totals.append([F(a,n),F(b,n)]);all0.append((n,a,b))
            for i,j in pairs:
                included.update((i,j))
                if rank and 'q20' not in (q(S[i]['h']),q(S[j]['h'])):outside[str(k)]+=1
    n,a,b=map(sum,zip(*all0))
    return dict(pairs=n,cells=len(totals),sites=len(included),equal=list(map(float,map(mean,zip(*totals)))),pool=[a/n,b/n],outside=outside)
def minimum(S,y,w):
    ans={}
    for mode in ('site','opening'):
        G=group([i for i,a in w.items() if (a>0)==bool(y[i])],lambda i:i if mode=='site' else S[i]['o'])
        ids=sorted(G.values(),key=lambda L:-sum(abs(w[i]) for i in L))
        for k,cond in [('size',lambda z:10*z>=1),('sign',lambda z:z>0)]:
            V=y.copy();ls=[]
            for L in ids:
                if not cond(dot(w,V)):break
                ls.append(L)
                for i in L:V[i]=1-V[i]
            assert not cond(dot(w,V))
            ans[mode+k]=[len(ls),ls,float(dot(w,V))]
    return ans
def extra(M,S,Y,B,other):
    def diag(V,roles=(0,1)):
        if not V:return None
        h=group(V,lambda k:M[k[0]]['h'])
        def est(j):
            return mean(mean(mean(mean(F(Y[i]) for i in V[k][j]) for k in t) for t in group(L,lambda k:k[0]).values()) for L in h.values())
        vals=[est(j) for j in range(len(roles))]
        d=[a-b for a,b in zip(vals,vals[1:])]
        return [len(V),sum(math.prod(map(len,t)) for t in V.values()),len({o for o,k in V}),len(h),list(map(float,vals)),list(map(float,d))]
    w=weights(M,B)
    D0={}
    shared={(key(other[o]),a) for o,a in blocks(flatten(other))}
    for k,fn in [('strict',lambda o,a:not any(M[o]['doubt'])),('prior',lambda o,a:M[o]['prev']),
                 ('common',lambda o,a:(key(M[o]),a) in shared),('wrapped',lambda o,a:'c*h' in a),
                 ('not_wrapped',lambda o,a:'c*h' not in a),('e',lambda o,a:'*e' in a),('other',lambda o,a:'*e' not in a)]:
        D0[k]=diag({t:v for t,v in B.items() if fn(*t)})
    U={}
    for a,L in group(B,lambda t:t[1]).items():
        sub={k:B[k] for k in L}
        U[a]=[diag(sub),float(sum(w[i]*Y[i] for k in L for t in B[k] for i in t))]
    D0['frame_first']=mean(t[0][-1][0] for t in U.values())
    D0['pooled']=mean(Y[i]-Y[j] for u,v in B.values() for i in u for j in v)
    for roles in ((0,1),(1,2),(0,1,2)):
        T=blocks(S,roles,lambda x:len(M[x['o']]['sites'])==3)
        a=diag(T,roles)
        V=[diag(t,roles) for k,t in omit(M,T)]
        D0[str(roles)]=[a,[[min(d),max(d)] for d in zip(*(v[-1] for v in V if v))],sum(v is None for v in V)]
    return D0,U
def produce(M,A,other):
    S=flatten(M);B=blocks(S);P=prepare(M,B,True);w=P[0];Y=[int(c in 'pf') for c in A]
    assert len(A)==len(S)
    t=evalA(S,Y,P)
    diag,terms=extra(M,S,Y,B,other)
    return dict(t,weights={str(i):str(v) for i,v in w.items()},diag=diag,frames=terms,
        changes=minimum(S,Y,w),forms=A,letters={a:float(dot(w,[x==a for x in A])) for a in 'pfkt'},
        across={str((r,b)):cross(S,Y,r,b) for r,b in itertools.product([False,True],repeat=2)})
def fixtures():
    for L in [[0,0],[1,-1,1],[3,0,-3],[1,1,1]]:
        assert flips(L)==[sum(sum(x*y for x,y in zip(L,T))>=sum(L) for T in itertools.product([-1,1],repeat=len(L))),2**len(L)]
    assert ['pora','kora']==[x+'ora' for x in 'pk']
if __name__=='__main__':
    safe();fixtures()
    if sys.argv[1]!='test':
        check('lockA');B=get('maskA')
        if sys.argv[1]=='cal':
            for w in W:
                if not (D/('calA'+w+'.json')).exists():put('calA'+w,calibrate(B[w]))
            t=gates({w:get('calA'+w) for w in W},2,40);put('gateA',t);print(t)
        elif sys.argv[1]=='measure':
            check('preA');start('measureA');M,A=read(True);assert M==B
            put('outA',{w:produce(B[w],A[w],B[W[1-i]]) for i,w in enumerate(W)})
        else:raise ValueError
