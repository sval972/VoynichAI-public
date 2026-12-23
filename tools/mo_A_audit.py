import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mo_A import *
def independent(M):
    S=flatten(M);E=edges(M);V=set(a['h'] for a in S)
    P=defaultdict(list)
    for i,j in E:P[tuple(sorted([S[i]['h'],S[j]['h']]))].append((i,j))
    H={h for e in P for h in e}
    weights={}
    for k in ['all',*sorted(H|set(map(q,H)))]:
        B=defaultdict(list)
        for (a,b),L in P.items():
            if k not in [a,b,q(a),q(b)]:
                B[a].append(L);B[b].append(L)
        W0=Counter()
        for h,t in B.items():
            for L in t:
                v=F(1,len(B)*len(t)*len(L))
                for i,j in L:W0[i]+=v;W0[j]-=v
        weights[k]=scale(W0)
    G=defaultdict(list)
    for i in sorted(weights['all'][1]):
        a=S[i]
        G[(*a['match'],a['offset'],a['width'],a['rank'])].append(i)
    return weights,list(G.values())
def verify(Z,Y,G,seed,t):
    v={k:sum(a for i,a in w.items() if Y[i]) for k,(d,w) in Z.items()}
    assert t['omits']=={k:a/Z[k][0] for k,a in v.items()}
    d,w=Z['all'];r=rng('shuffle',*seed);b=1
    for a in t['disruptions']:
        val=0
        for l in G:
            ids=l.copy();r.shuffle(ids)
            val+=sum(w[i] for i,j in zip(l,ids) if Y[j])
        assert val/d==a
        b+=val>=v['all']
    assert b==t['tail'] and t['gates']==[v['all']*10>=d,min(v.values())>0,20*b<=len(t['disruptions'])+1]
    assert t['ok']==all(t['gates'])
def audit(w,M,real):
    Z,G=independent(M);S=flatten(M)
    if not real:
        C=get('calA'+w)
        for r,V in enumerate(C):
            for k,t in enumerate(V):verify(Z,draw(M,S,r,k),G,(w,r),t)
        return
    T=get('outA')[w];Y=[int(a in 'pf') for a,b in T['forms']]
    verify(Z,Y,G,(w,'real'),T)
    d,X=Z['all'];assert all(F(v,d)==F(T['weights'][str(i)]) for i,v in X.items())
    b=sum(a for i,a in X.items() if Y[i])
    for name,(n,L,z) in T['flips'].items():
        typ,gate=name.split('_');R=defaultdict(int)
        for i,a in X.items():
            if Y[i]==(a>0):R[i if typ=='site' else S[i][typ]]+=abs(a)
        v=sorted(R.values(),reverse=True)
        ok=lambda x:x*10>=d if gate=='size' else x>0
        assert not ok(b-sum(v[:n])) and (n==0 or ok(b-sum(v[:n-1])))
        y=Y.copy()
        for ll in L:
            for i in ll:y[i]=1-y[i]
        (p0,p1),_=direct(S,edges(M),y)
        assert float(p0-p1)==z and p0-p1==F(b-sum(v[:n]),d)
    u=v=F(0)
    for l in G:
        n=len(l);m=sum(Y[i] for i in l)
        a=sum(X[i] for i in l);b=sum(X[i]**2 for i in l)
        mu=F(m*a,n);u+=mu
        v+=F(m*b,n)+F(m*(m-1)*(a*a-b),n*(n-1))-mu**2
    assert T['moments']==[float(u/d),float(v/d**2)]
def test():
    M=[dict(p=str(j),n=1,kind='P0',h='q%d-x'%j,d='1',section='H',var='A',totals=[1-i,i],sites=[dict(line=i,rank=1,width=3,offset=0,seg=1)]) for j,i in enumerate([0,1,0,1])]
    z,g=independent(M);s=flatten(M)
    for y in itertools.product(range(2),repeat=4):
        t=evaluate(list(y),law(s,edges(M)),g,('toy',),10)
        verify(z,y,g,('toy',),t)
if __name__=='__main__':
    safe();test()
    if sys.argv[1]!='test':
        check('lockA');real=sys.argv[1]=='real'
        for w,M in get('maskA').items():audit(w,M,real)
        if not real:assert get('gateA')==gate({w:get('calA'+w) for w in W})
        put('auditA'+sys.argv[1],dict(ok=True))
