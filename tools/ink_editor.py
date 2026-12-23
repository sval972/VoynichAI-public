import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ink_stock import *
"""Paper arithmetic only. No file or corpus readers called."""
import itertools
from fractions import Fraction as F
from collections import Counter,defaultdict
def run():
    # Printed unique-site counts. X=IT, Z=ZL (0,1,2 = join,doubt,split).
    M={(x,z):F(k) for x,v in enumerate([[337,27,0],[14,47,202]]) for z,k in enumerate(v)}
    assert sum(M.values())==627
    # Exhaustion of all weak orders on six occupied-or-empty cells by scanning ranks.
    states=[j for j in M if M[j]]
    def possible(L):
        return any(all(a<=b and c<=d for (a,c),(b,d) in zip(t,t[1:])) for t in itertools.permutations(L))
    assert not possible(states)
    assert possible([(0,0),(1,0),(1,1),(1,2)])
    # A three-category reader with fixed residual high/low distributions.
    def latent(u):
        w=Counter()
        for z in range(3):
            w[0,0,z]=M[0,z];w[0,1,z]=u*M[0,z]
            w[1,1,z]=M[1,z]-w[0,1,z]
            assert w[1,1,z]>=0 and w[0,1,z]*M[0,0]==w[0,1,0]*M[0,z]
        assert all(sum(w[h,x,z] for h in range(2))==v for (x,z),v in M.items())
        return w
    for u in [F(0),F(1,40),F(14,337)]:latent(u)
    # Alternative partial inheritance. Exact half copy plus independent new random draw given IT.
    for x,r in enumerate([364,263]):
        residual=[2*M[x,z]/r-int(z==2*x) for z in range(3)]
        assert min(residual)>=0 and sum(residual)==1
        assert all((residual[z]+int(z==2*x))*r/2==M[x,z] for z in range(3))
    assert F(27,364)!=F(47,263)
    # Selection illustration. Outside the frame use 30 singletons with IT 0 and Z 2.
    # Tiny cross-sheet example of the frame mechanism, not reconstruction of the historical cells.
    for N in range(1,5):
        cases=[('inside',0,0,0),('inside',1,1,2)]+[(j,0,0,2) for j in range(N)]
        retain=[a for a in cases if any(a[0]==b[0] and a[1]!=b[1] and a[2]!=b[2] for b in cases)]
        assert len(retain)==2 and not any(a[2]==0 and a[3]==2 for a in retain)
    # Third judgment, conditional independence in the selected distribution.
    w=latent(F(1,40));T=Counter()
    for (h,x,z),v in w.items():
        for b in range(2):T[x,z,b]+=v*F(9 if b==h else 1,10)/627
    def E(fn):return sum(p*fn(x,z,b) for (x,z,b),p in T.items())
    A=[lambda x,z,b:x,lambda x,z,b:int(z==2),lambda x,z,b:b]
    a,b,c=map(E,A)
    def cov(i,j):return E(lambda *v:A[i](*v)*A[j](*v))-E(A[i])*E(A[j])
    r,s,t=cov(0,1),cov(0,2),cov(1,2)
    triple=E(lambda x,z,y:(x-a)*(int(z==2)-b)*(y-c))
    v=1/(4+triple**2/(r*s*t))
    pi=sum(m for (h,x,z),m in w.items() if h==1)/627
    assert pi*(1-pi)==v and (triple>0)==(pi<.5)
    diffs=[F(40,41),F(202,627)/pi,F(4,5)]
    for d,u in zip(diffs,[r*s/t,r*t/s,s*t/r]):assert u==v*d*d
    for j in range(3):
        zbar=E(lambda x,z,b:int(z==j))
        D=(E(lambda x,z,b:b*int(z==j))-c*zbar)/(v*diffs[2])
        assert zbar-pi*D==M[0,j]/364
    # Pure copy B=X irrespective of latent representation.
    assert all(sum(T[x,z,b] for b in range(2))==M[x,z]/627 for x,z in M)
    for u in (0,F(1,40)):
        G=Counter()
        for (h,x,z),m in latent(u).items():G[x,z,x]+=m
        assert G==Counter({(x,z,x):m for (x,z),m in M.items()})
    return [str(u) for u in [pi,v,r,s,t,triple,T[1,0,1]*627/14]]
if __name__=='__main__':
    assert __debug__
    print(run())
