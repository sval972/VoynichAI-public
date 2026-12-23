"""Invented third labels only. Input limited to pairing and sheet identity."""
import sys,math
from fractions import Fraction as F
from itertools import product
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rc_frame as f
def prob(k,p):return p if k else 1-p
def law(copy,derived,prior=F(1,2)):
    out=Counter()
    for h,a,b,c in product([0,1],repeat=4):
        pa=prob(a==h,F(4,5))
        pb=prob(a==b,F(17,25)) if copy else prob(b==h,F(4,5))
        pc=prob(a==c,F(17,25)) if derived else prob(c==h,F(4,5))
        out[a,b,c]+=prob(h,prior)*pa*pb*pc
    assert sum(out.values())==1
    return out
def margin(t):
    return [sum(t[i,j,k] for k in (0,1)) for i,j in product((0,1),repeat=2)]
def equal(t):
    return sum(p for (a,b,c),p in t.items() if c==b)
def tail(n):
    # Smallest number of wins yielding an inclusive upper tail <= .05.
    z=0
    for j in range(n,-1,-1):
        z+=math.comb(n,j)
        if 20*z>2**n:return j+1
def exact(m,p,q):
    # P(C=1 | A=1), P(C=1 | A=0)
    u=p*(1-q);v=q*(1-p)
    return sum(math.comb(m,j)*math.comb(j,k)*u**k*v**(j-k)*(1-u-v)**(m-j)
            for j in range(m+1) for k in range(tail(j),j+1))
def check():
    X=law(False,False);Y=law(True,False);Z=law(True,True)
    assert margin(X)==margin(Y)==margin(Z)==[F(17,50),F(4,25),F(4,25),F(17,50)]
    assert law(False,True)==Z==Y and X!=Y
    assert equal(X)==F(17,25) and equal(Y)==F(353,625)
    for m in range(8):
        assert exact(m,.5,.5)<=.05 and tail(m)>m if m<5 else tail(m)<=m
    return {name:dict(triples=[str(z[k]) for k in sorted(z)],BC=str(equal(z)),AB=list(map(str,margin(z)))) for name,z in
        [('independent',X),('shared',Y),('derived',Z),('unequal_independent',law(False,False,F(13,20))),('unequal_shared',law(True,False,F(13,20)))]}
def panels(pairs):
    m=len(pairs)
    assert m and all(a!=b for a,b in pairs)
    k=sorted(set(sum(pairs,[])))
    H=np.array([[k.index(x) for x in pair] for pair in pairs])
    r=np.random.default_rng(242703)
    n=2000
    sheet=r.random((n,len(k)))[:,H]
    obs=r.random((n,m,2))
    mask=r.random(obs.shape)
    exists=r.random((n,len(k)))[:,H]
    T=np.array([tail(i) for i in range(m+1)])
    out={}
    for mode,p,q in [('fair',.5,.5),('balanced',.68,.32),('unequal',.2+.6*52/59,.2+.6*13/41)]:
        for source,U in [('iid',obs),('shared',sheet)]:
            # One indicator for agreeing with IT at each site. Clustered versions
            # use one uniform error draw per sheet, with role-specific probabilities.
            c=U<np.array([p,1-q])
            for a,b in product([0,.2],repeat=2):
                valid=((mask>=a)&(exists>=b)).all(axis=2)
                wins=(valid&c.all(axis=2)).sum(axis=1)
                losses=(valid&(~c).all(axis=2)).sum(axis=1)
                calls=wins>=T[wins+losses]
                out[f'{mode}/{source}/{a}/{b}']=[int(calls.sum()),float(valid.sum(axis=1).mean()),float((wins+losses).mean()),int((valid.sum(axis=1)==0).sum())]
    return dict(pairs=m,sheets=len(k),exact=[exact(m,p,q) for p,q in [(.5,.5),(.68,.32),(.2+.6*52/59,.2+.6*13/41)]],stress=out)
if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):raise RuntimeError
    if sys.argv[1:]==['check']:
        print(check());print(panels([[i%4,(i+1)%4] for i in range(12)])['exact'])
    elif sys.argv[1:]==['plan']:
        # Only line indices of the certificate plus the corresponding sheet fields.
        rows=f.load('frame')
        pairs=[[rows[i]['sheet'] for i in pair] for pair in f.load('gc')['certificate']['match']]
        result=dict(toy=check(),planning=panels(pairs) if pairs else None)
        f.save('ancestry',result)
        if pairs:print(result['planning']['exact'])
    else:raise ValueError
