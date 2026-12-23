"""A. Aggregate mixture distances, certificates and contribution ledgers."""
import sys,math
from collections import defaultdict,Counter
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ap_frame as f,ap_compare as p
def plus(v):return [sum(col) for col in zip(*v,strict=True)]
def avg(v):return [a/len(v) for a in plus(v)]
def fixed(t):
    e,g,i=t
    knots={F(0),F(1)}
    for x,y,z in zip(e,g,i):
        if x!=z and 0<=(k:=(y-z)/(x-z))<=1:knots.add(k)
    vals={k:sum(abs(y-z-k*(x-z)) for x,y,z in zip(e,g,i))/2 for k in knots}
    d=min(vals.values())
    K=sorted(k for k,v in vals.items() if v==d)
    return dict(tv=float(d),distance=str(d),interval=[str(K[0]),str(K[-1])])
def free(parts):
    import numpy as np
    # Maximize s.(g-i)-sum(t) over unit-box scores and t>=0 with t_j>=s.(e_j-i_j).
    n=len(parts);m=len(parts[0][0])
    rows=[p.dif(a,c) for a,b,c in parts];b=plus([p.dif(b,c) for a,b,c in parts])
    M=np.zeros((n+m+1,2*(m+n)+1))
    M[:n,:m]=rows;M[:n,m:m+n]=-np.eye(n)
    M[n:-1,:m]=np.eye(m);M[n:-1,-1]=1;M[:-1,m+n:-1]=np.eye(m+n)
    M[-1,:m]=[-x for x in b];M[-1,m:m+n]=1
    B=np.arange(m+n,2*(m+n))
    for _ in range(20000):
        J=np.flatnonzero(M[-1,:-1]<-1e-11)
        if not len(J):break
        j=J[0];I=np.flatnonzero(M[:-1,j]>1e-11)
        a=M[I,-1]/M[I,j];k=min(I[a<=a.min()+1e-11],key=B.__getitem__)
        M[k]/=M[k,j]
        factors=M[:,j].copy();factors[k]=0
        M-=factors[:,None]*M[k]
        B[k]=j
    x=np.zeros(2*(m+n));x[B]=M[:-1,-1]
    def clip(v):return [F(float(y)).limit_denominator(10**8) for y in np.clip(v,0,1)]
    s=clip(x[:m]);lam=clip(M[-1,m+n:m+n+n])
    upper=sum(abs(y-z) for y,z in zip(b,plus([[u*k for u in r] for k,r in zip(lam,rows)])))/2
    lower=max(F(0),p.dot(b,s)-sum(max(0,p.dot(r,s)) for r in rows))
    assert lower<=upper
    return dict(lo=str(lower),hi=str(upper),interval=[float(lower),float(upper)],tight=upper-lower<=F(1,10**8),
                score=list(map(str,s)),mix=list(map(str,lam)))
def original(R):
    H=defaultdict(list)
    for r in R:
        a=r['A']
        H[r['h']].append([[F(sum(a[j]==b for j in t),len(t)) for b in f.ABC] for t in [[0],[f.gi(r)],f.ords(r,True)]])
    P=[avg([avg([v[i] for v in L]) for L in H.values()]) for i in range(3)]
    return dict(roles=[list(map(float,v)) for v in P],fixed=fixed(P))
def mixtures(R):
    c=f.cells(R);w=p.weights(c);A=p.sample(R,None)
    B,D=p.vectors(c,A,25)
    X={}
    for u,T in [('all',B),*p.omissions(B)]:
        n=len(T);z=sorted(T)
        sheet=[[[F(x,D*n) for x in t] for t in T[h]] for h in z]
        cells=[[[w[k]*F(sum(A[i][j]==a for i,j in row),len(row)*n) for a in range(25)] for row in t] for k,t in c.items() if k[0] in T]
        fixedT=fixed([plus(t) for t in zip(*sheet)])
        X[u]=dict(fixed=fixedT,sheet=free(sheet),cell=free(cells))
    return X
def ledger(R,rec,common,side):
    c=f.cells(R,side);w=p.weights(c)
    S={q:[F(v,d) for v in a] for q,(a,d) in rec['fold'].items()}
    out={};by=defaultdict(lambda:defaultdict(list));mass=Counter()
    keep=[set() for i in range(3)];cnt=defaultdict(Counter)
    for k,t in c.items():
        h,b,l=k;g=f.q(h)
        unit=['all','sheet '+h,'gathering '+g,'width '+str(l)]
        for r,ids in enumerate(t):
            for i,j in ids:
                a=R[i]['A'][j];v=S[g][f.ABC.index(a)]*w[k]/len(ids)
                for name in unit+['split '+R[i]['label']]:
                    by[name][r].append((a,v))
                    mass[name,r]+=w[k]/len(ids)
                keep[r].add(i);cnt['all'][r]+=1
                if not R[i]['uncertain']:cnt['certain'][r]+=1
                if f.key(R[i]) in common:cnt['common'][r]+=1
    for name,z in by.items():
        def stats(exclude):
            vals=[sum(v for a,v in z[i] if a not in exclude)/mass[name,i] for i in range(3)]
            return list(map(float,vals+p.gaps(vals)))
        out[name]=dict(mass=[float(mass[name,i]) for i in range(3)],full=stats(''),o=stats(f.ABC.replace('o','')),q=stats(f.ABC.replace('q','')),rest=stats('oq'))
    assert out['all']['full']==rec['val']+rec['gaps']
    rows=[sorted(v) for v in keep]
    return dict(terms=out,counts={n:[v[i] for i in range(3)] for n,v in cnt.items()},rows=rows,
                certain=[sum(not R[i]['uncertain'] for i in t) for t in rows],common=[sum(f.key(R[i]) in common for i in t) for t in rows])
def test():
    t=[[F(int(a),10) for a in s] for s in ['523','226','253']]
    assert fixed(t)['interval']==['0','1'] and free([t])['lo']=='3/10'
    l=[[[F(a,2),F(1-a,2)] for a in z] for z in [(1,1,0),(0,1,1)]]
    assert free(l)['hi']=='0' and fixed([plus(x) for x in zip(*l)])['distance']=='1/2'
if __name__=='__main__':
    f.safe();test()
    if sys.argv[1:]==['produce']:
        f.check('lock');f.check('split_fix');assert f.get('verified_native')['ok']
        B=f.read(False);M=f.get('measurement')
        common=set.intersection(*(set(map(f.key,t)) for t in B.values()))
        X={w:dict(original=original(R),regions=mixtures(R),**{k:ledger(R,t,common,k=='side') for k,t in M[w].items()}) for w,R in B.items()}
        for k in ['main','side']:
            ci=[len(set.intersection(*({f.key(R[i]) for i in X[w][k]['rows'][j]} for w,R in B.items()))) for j in range(3)]
            for w in f.W:X[w][k]['both_retained']=ci
        f.put('geometry',X)
    else:assert sys.argv[1:]==['test']
