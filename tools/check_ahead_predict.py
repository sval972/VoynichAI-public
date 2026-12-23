from pathlib import Path
import math,sys
from itertools import product
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ahead_run as r
from ahead_run import a,g,m,np
def check():
    # Independent two-point margin including duplicate column case.
    for n in (1,2):
        X=[m.Features(tuple(['x']*n),('a','a')),m.Features(tuple(['y']*n),('a','a'))]
        coef,p,info=m.fit(X,np.array([1.,0.]))
        d=math.log(p[0]/(1-p[0]))
        assert abs(d-n/(1+math.exp(d)))<1e-6
    C=[]
    G={}
    bank={}
    for i in range(10):
        for j in range(4):
            z=a.p.Row('I',str(i),'q'+str(i//2)+'-'+str(i),'T',j+1,5,(1,2,3),False,False,('P',None,'s',None,'v'),True,'+',j,0)
            c=a.Case(z,2,i%5,'U',())
            C.append(c)
            G[z.key]=(int((i+j)%3==1) if j<3 else None,'')
            bank['I',z.key]=('abc','abc' if j==1 else 'axc','def')
    train=[c for c in C if c.fold and G[c.key][0]!=None]
    xs=list(r.stream(train,bank))
    y=np.array([G[c.key][0] for c in train])
    coef,p,_=m.fit(xs,y)
    # Build dense design from independent explicit feature sums.
    def count(x,k):
        if k==(None,):return 1.
        i,v=k
        if i=='s':return sum(a.shape(w)==v for w in x.words)/math.sqrt(len(x.words))
        return int(x.fields[i]==v)
    M=np.array([[count(x,k) for k in coef] for x in xs])
    b=np.zeros(len(coef))
    D=np.diag([float(k!=(None,)) for k in coef])
    for _ in range(15):
        h=1/(1+np.exp(-M@b))
        b-=np.linalg.solve(M.T@np.diag(h*(1-h))@M+D,M.T@(h-y)+D@b)
    np.testing.assert_allclose(p,h,atol=1e-7)
    ix,B,log=m.corrections(xs,y,p,'toy')
    assert min(log['changed'])>0 and not B[ix['def']].any()
    for t in range(40):
        L=[(i,w) for i,x in enumerate(xs) for w in x.words]
        if t:
            groups=defaultdict(list)
            for j in m.rng('disrupt','toy',t).permutation(len(L)):
                groups[a.shape(L[j][1])].append(L[j][1])
            L=[(i,groups[a.shape(w)].pop(0)) for i,w in L]
        def raw(w):
            indices=[i for i,v in L if v==w]
            return sum((y[i]-p[i])/math.sqrt(len(xs[i].words)) for i in indices)/(4+sum(p[i]*(1-p[i])/len(xs[i].words) for i in indices))
        for w,k in ix.items():
            assert abs(B[k,t]-raw(w)+np.mean([raw(v) for i,v in L if a.shape(v)==a.shape(w)]))<1e-12
    u=m.Features((90,),('new','new'))
    assert np.ptp(m.predict(u,coef,ix,B))==0
    P,z=r.forecast(C,G,bank,'toy',{})
    x=next(r.stream(C,bank))
    assert x==m.features(C[0],tuple(reversed(x.words)))
    short=[c for c in C if c.fold or c==C[0]]
    alt=bank.copy()
    for c in C[1:]:
        if not c.fold:alt['I',c.key]=('zz',)*3
    # Test actual forward scoring with assessors withheld for this fold.
    for held in [C,short]:
        def one():
            for c in held:
                if not c.fold: yield m.features(c,alt['I',c.key])
        vals,_,_=m.fold(xs,list(y),one(),('toy',0))
        np.testing.assert_array_equal(P[0],vals[0])
    masked={k:((1 if v[0]!=1 else None),'x') if int(k[0])%5==0 else v for k,v in G.items()}
    assert np.array_equal(P[0],r.forecast(C,masked,alt,'toy',{})[0][0])
    assert r.make([a.replace(c.row,opening=c.row.number==1) for c in C[:4]],{'0':'U'},{'q0-0':0})[0][1].k==2
    g.audit(C,G,P,g.summarize(C,G,P))
    T=np.full(P.shape,.5)
    assert g.summarize(C,G,T)['matched']['all']['credit']==[.5,.5]
    S=C[:6]
    y=np.array([1,0,1,-1,-1,-1])
    Z=np.random.default_rng(71).uniform(.1,.9,(6,4))
    M=[]
    for j in product([0,1],repeat=3):
        t=y.copy()
        t[t<0]=j
        L=np.log2(np.where(t[:,None],Z,1-Z))
        L=(L[:4].mean(axis=0)+L[4:].mean(axis=0))/2
        M.append([*L[:2],L[1]-L[0],L[1]-L[2],L[1]-L[3]])
    np.testing.assert_allclose(g.bounds(S,y,Z),[np.min(M,axis=0),np.max(M,axis=0)])
    assert r.synthetic([c.row for c in C],C,G,3)['null']==r.synthetic([c.row for c in C],C,masked,3)['null']
    print('dense fit, 40 explicit residual tables, holdout isolation, ties, completion bounds and null passed')
if __name__=='__main__':check()
