"""Finite conditional probability checks independent of historical outcomes."""
from fractions import Fraction as F
from itertools import product
from math import exp,log
import numpy as np
from tools.paired_law_practice import copy_scores,registry,reference_log,models
from tools.actual_geometry_sign_practice import law


def fixtures():
    # Exhaust the offset paths, including two fragment ends and a singleton donor.
    donor=[np.array([1,0]),np.array([0])];tape=[1,0,0]
    def mass(line):
        total=F(0)
        for path in product(range(3),repeat=len(line)):
            p=F(1,3)
            for j,(k,v) in enumerate(zip(path,line)):
                if j:
                    prev=path[j-1]
                    p*=F(1,3) if prev in (1,2) else F(1,24)+F(7,8)*(k==prev+1)
                p*=F(49,50) if v==tape[k] else F(1,100)
            total+=p
        return total
    refs=models([np.array([0,1,1,2,1,2,0,0])],3)
    _,u,tri=law(donor,3)
    for starts in product(range(3),repeat=2):
        sums=np.zeros(4)
        for x,y in product(range(3),repeat=2):
            v=np.array([*starts,x,y])
            cp=exp(copy_scores(donor,[v],3)[0])
            assert abs(cp-float(mass(v)/mass(starts)))<1e-13
            ext,n=reference_log([v],[0,1,2],[0],refs)
            sums += [cp,exp(ext),tri[starts[0],starts[1],x]*tri[starts[1],x,y],u[x]*u[y]]
        assert np.max(abs(sums-1))<1e-13
    assert any(abs(sum(copy_scores(donor,[v],3))-sum(copy_scores([np.array(tape)],[v],3)))>.001
               for v in product(range(3),repeat=3))
    assert registry([26],range(26)) is None
    # Exact finite probabilities include zero masses. Zero/zero never releases.
    ps=[(F(1),F(0),F(0)),(F(0),F(1),F(0))]
    qs=[(F(1,20),F(1,20),F(9,10)),(F(0),F(1,40),F(39,40))]
    def accepted(p,q,i):
        return p[i]>0 and p[i]>=20*q[i]
    for p,q in product(ps,qs):
        for a,b in ((p,q),(q,p)):
            assert sum(b[i] for i in range(3) if accepted(a,b,i))<=F(1,20)
    # A predictive choice from an earlier, supplied coin and an abstaining branch.
    # Identical correlated views have the same error mass as one view.
    for q in qs:
        for branch,p in enumerate(ps+[None]):
            accept=[False]*3 if p is None else [all(accepted(p,n,i) for n in qs) for i in range(3)]
            error=sum(q[i] for i in range(3) if accept[i] and accept[i])
            assert error<=F(1,20)
    assert sum(qs[0][i] for i in range(3) if accepted(ps[0],qs[0],i))==F(1,20)
    assert not accepted(ps[0],qs[1],2) and not accepted(ps[1],qs[1],0)
    # Illicitly select P after seeing outcome 0 or 1 and the bound doubles.
    assert sum(qs[0][i] for i in range(3) if any(accepted(p,qs[0],i) for p in ps))==F(1,10)
    from tools.shared_grade_prefix_copy import fixtures as shared_completion
    shared_completion()


if __name__=="__main__":fixtures();print("Finite probabilities, seams, selections and union-null examples verified.")
