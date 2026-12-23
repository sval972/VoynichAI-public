from math import comb,exp
from itertools import product
import numpy as np
from src.statistics import currier_hidden_direction as s


def test_finite_margin_laws_and_group_swap():
    for n,m,t,omega in product(range(1,5),range(1,5),range(1,7),(.25,1.,4.)):
        if t>=n+m:continue
        ks=list(range(max(0,t-m),min(t,n)+1))
        base=np.array([comb(n,k)*comb(m,t-k) for k in ks],float)
        base/=base.sum()
        model=[]
        for j,k in enumerate(ks):
            v=s.allocation(n,m,t,k,omega,False)
            assert np.allclose(v,s.allocation(n,m,t,k,omega,True))
            mirror=s.allocation(m,n,t,t-k,omega,True)
            assert np.allclose(v,mirror[[0,2,1]])
            model.append(base[j]*np.exp(v))
        assert np.allclose(np.array(model).sum(axis=0),1)


def test_shared_state_marginal_predicts_disjoint_challenge():
    d=np.log([1.,4.,.25])
    c=np.log([1.,3.,1/3])
    p=np.exp(s.PRIOR)
    pred=exp(s.lse(s.PRIOR+d+c)-s.lse(s.PRIOR+d))
    assert abs(pred-np.dot(p*np.exp(d)/np.dot(p,np.exp(d)),np.exp(c)))<1e-12
    assert pred>np.dot(p,np.exp(c))
    assert s.half((("",4,1,False),("p","aa")))==s.half((("H",4,1,True),("p","aa")))
