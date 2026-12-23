import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opens_mask import *
# Two editions with the same marginals. No estimated manuscript quantities.
def overlap(p,c):
    J=Counter()
    for a,b,take in itertools.product((0,1),repeat=3):
        J[a,a if take else b]+=(p if a else 1-p)*(p if b else 1-p)*(c if take else 1-c)
    assert sum(J.values())==1
    assert sum(x*v for (x,y),v in J.items())==sum(y*v for (x,y),v in J.items())==p
    assert J[1,1]==(1-c)*p*p+c*p
    return J[1,1]

def growth(p,n):
    # Each training pair always contains A and B in either order.
    s=F()
    for x in range(n+1):
        v=p if 2*x>n else 1-p if 2*x<n else F(1,2)
        s+=math.comb(n,x)*p**x*(1-p)**(n-x)*v
    t=F()
    for a in itertools.product((0,1),repeat=n+1):
        d=2*sum(a[:-1])-n
        v=F(1,2) if not d else int((d>0)==bool(a[-1]))
        t+=v*p**sum(a)*(1-p)**(n+1-sum(a))
    assert s==t
    return s
if __name__=='__main__':
    safe()
    print([str(overlap(F(3,4),F(i,2))) for i in range(3)])
    print([str(growth(F(3,4),n)) for n in (1,2,3,5,9)])
