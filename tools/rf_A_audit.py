"""Reconstruct from cross products and independent exact sign sums."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rf_A import *
def exact(V):
    from collections import Counter
    target=sum(V)
    n=math.lcm(*(x.denominator for x in V))
    d=Counter({0:1})
    for v in V:
        t=int(v*n);next0=Counter()
        for k,a in d.items():
            next0[k+t]+=a;next0[k-t]+=a
        d=next0
    return [sum(a for k,a in d.items() if k>=target*n),sum(d.values())]
def direct(S,y):
    pairs=[]
    for o,L in group(range(len(S)),lambda i:S[i]['o']).items():
        for i in L:
            if S[i]['j']:continue
            for j in L:
                if S[j]['j']==1 and S[i]['frame']==S[j]['frame']:pairs.append((S[i]['h'],o,S[i]['frame'],i,j))
    c=group(pairs,lambda t:t[:3])
    return {k:F(sum(y[i]-y[j] for *_,i,j in L),len(L)) for k,L in c.items()}
def verify(S,y,z,real):
    V=direct(S,y)
    by=group(V,lambda x:x[1])
    O={o:mean(V[k] for k in t) for o,t in by.items()}
    H=group(O,lambda o:by[o][0][0])
    A={h:mean(O[o] for o in L) for h,L in H.items()}
    assert float(mean(A.values()))==z['gain']
    Q=group(A,q)
    assert exact(list(A.values()))==z['sheet_flip'] and exact([sum(A[h] for h in L) for L in Q.values()])==z['gathering_flip']
    for k,t in z['omit'].items():
        tag,v=k.split(' ')
        if tag in ['sheet','gathering']:d=mean(x for h,x in A.items() if v not in [h,q(h)])
        else:
            a=A.copy()
            for h in ({h for h,o,j in V if j==v} if tag=='frame' else [by[int(v)][0][0]]):
                vals=[]
                for o in H[h]:
                    t0=[V[k] for k in by[o] if (k[2] if tag=='frame' else str(o))!=v]
                    if t0:vals.append(mean(t0))
                if vals:a[h]=mean(vals)
                else:del a[h]
            d=mean(a.values())
        assert t==float(d)
    gates0=[10*mean(A.values())>=1,*[min(t for k,t in z['omit'].items() if k.startswith(l))>0 for l in ['sheet','gathering','frame']],z['sheet_flip'][0]*20<=2**len(A)]
    assert gates0==z['gates'] and z['ok']==all(gates0)
    if real:
        w={int(i):F(v) for i,v in z['weights'].items()}
        for name,(k,ids,gain) in z['changes'].items():
            Y=y.copy()
            for g in ids:
                for i in g:Y[i]=1-Y[i]
            T=direct(S,Y)
            new=mean(mean(mean(T[t] for t in by[o]) for o in L) for L in H.values())
            assert float(new)==gain
            loss=Counter()
            for i,x in w.items():
                if (x>0)==bool(y[i]):loss[i if name.startswith('site') else S[i]['o']]+=abs(x)
            def ok(x):return 10*x>=1 if name.endswith('size') else x>0
            assert not ok(new) and (not k or ok(mean(A.values())-sum(t for _,t in loss.most_common(k-1))))
def test():
    fixtures()
    for a in [[0,-1,1],[0,0],[1,1,0,1]]:assert exact(a)==flips(a)
    M=[dict(p=str(i),n=1,kind='P0',h='q%d-1'%i,totals=[1,1],d='1',section='H',var='A',sites=[[dict(frame=a,seg=1)] for j in range(2)]) for i,a in enumerate('aaabbb')]
    S=flatten(M);P=prepare(M,blocks(S));y=[1,0]*6
    verify(S,y,evalA(S,y,P),False)
if __name__=='__main__':
    safe();test()
    if sys.argv[1]!='test':
        check('lockA')
        for w,M in get('maskA').items():
            S=flatten(M)
            if sys.argv[1]=='cal':
                for j,V in enumerate(get('calA'+w)):
                    for c,t in enumerate(V):verify(S,draws(M,S,blocks(S),j,c),t,False)
            else:
                t=get('outA')[w];verify(S,[int(x in 'pf') for x in t['forms']],t,True)
        if sys.argv[1]=='cal':assert get('gateA')==gates({w:get('calA'+w) for w in W},2,40)
        put('auditA'+sys.argv[1],{'ok':True})
