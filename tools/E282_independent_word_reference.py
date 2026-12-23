"""Per-word suffix likelihood and prefix expected moments; no shared graph."""
from math import exp

def prepare(units,bound,theta):
    weights=tuple(exp(t) for t in theta)
    den=[1.]+[1+sum(weights[u*bound+k-1] for u in range(len(units)) for k in range(1,r+1)) for r in range(1,bound+1)]
    return units,bound,weights,den

def word_statistics(raw,word,prepared):
    units,bound,weights,den=prepared;n,m=len(word),len(raw)
    matches=[tuple((u,len(unit)) for u,unit in enumerate(units) if raw.startswith(unit,j)) for j in range(m)]
    back=[[0.]*(m+1) for _ in range(n+1)];back[n][m]=1.
    for i in range(n-1,-1,-1):
        r=min(bound,n-i);d=den[r]
        for j in range(m-1,-1,-1):
            total=back[i+1][j+1] if word[i]==raw[j] else 0.
            total+=sum(weights[u*bound+k-1]*back[i+k][j+size] for u,size in matches[j] for k in range(1,r+1))
            back[i][j]=total/d
    q=back[0][0]
    if not q:return q,{},[0.]*len(weights)
    if q<1e-280:raise FloatingPointError('independent positive word probability below floor')
    forward=[[0.]*(m+1) for _ in range(n+1)];forward[0][0]=1.
    opportunities={};chosen=[0.]*len(weights)
    for i in range(n):
        r=min(bound,n-i);d=den[r]
        for j in range(m):
            f=forward[i][j]
            if not f or not back[i][j]:continue
            opportunities[r]=opportunities.get(r,0.)+f*back[i][j]/q
            if word[i]==raw[j] and back[i+1][j+1]:forward[i+1][j+1]+=f/d
            for u,size in matches[j]:
                for k in range(1,r+1):
                    if not back[i+k][j+size]:continue
                    index=u*bound+k-1;mass=f*weights[index]/d
                    forward[i+k][j+size]+=mass;chosen[index]+=mass*back[i+k][j+size]/q
    assert abs(forward[n][m]-q)<1e-12
    return q,opportunities,chosen

def fixtures():
    from fractions import Fraction as F
    from tools.E281_independent_reference import enumerate_paths
    from itertools import product
    checks=0
    for units in [('x','xy'),('a','aa'),('ü','xy')]:
        for theta in [[0.]*4,[.3,-.4,.1,.5]]:
            prepared=prepare(units,2,theta)
            for n in range(5):
                for letters in product('ab',repeat=n):
                    word=''.join(letters);ref,_=enumerate_paths(word,units,prepared[2])
                    for raw,(q,mm,cc) in ref.items():
                        actual,m,c=word_statistics(raw,word,prepared);assert abs(actual-float(q))<1e-10
                        expected={len(mask)//len(units):float(value/q) for mask,value in mm.items()}
                        assert set(m)==set(expected) and all(abs(m[r]-v)<1e-10 for r,v in expected.items())
                        assert all(abs(c[k]-float(cc.get(k,F())/q))<1e-10 for k in range(4));checks+=1
    return checks
