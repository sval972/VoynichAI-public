"""Independent faces from one identical word law, no fitted model or native data."""
from math import comb,sqrt,fsum,isclose
from itertools import product
from collections import Counter

def coord(n,k):
    return fsum(comb(n,x)*(k-1)**(n-x)/k**n*sqrt(x/n) for x in range(1,n+1))

def pair(n,m,k):return k*coord(n,k)*coord(m,k)
def inner(a,b,c,d,k):
    return k*(coord(a,k)-coord(b,k))*(coord(c,k)-coord(d,k))

def verify():
    for k in (2,3):
        for n,m in ((1,1),(2,1),(3,2),(3,3)):
            z=0
            for seq in product(range(k),repeat=n+m):
                a,b=Counter(seq[:n]),Counter(seq[n:])
                x=fsum(sqrt(a[t]*b[t]/(n*m)) for t in range(k))
                z+=x
                need=fsum(sqrt(a[t]/n)*sqrt(b[t]/m) for t in range(k))
                assert isclose(x,need)
            assert isclose(pair(n,m,k),z/k**(n+m))
    v=0
    for seq in product(range(2),repeat=8):
        lhs,rhs=seq[:4],seq[4:]
        def diff(s):
            return [sqrt(s[:3].count(a)/3)-float(s[3]==a) for a in range(2)]
        v+=sum(x*y for x,y in zip(diff(lhs),diff(rhs)))
    assert isclose(v/256,inner(3,1,3,1,2),abs_tol=1e-13)

if __name__=='__main__':
    verify()
    for k in (16,64):
        for n,m in ((20,10),(110,100),(10,20),(100,100)):
            print(k,n,m,'overlap, mean delta (uniform projection), cross with independent 20/10, expected squared distance',
                  *(round(v,8) for v in (pair(n,m,k),sqrt(k)*(coord(n,k)-coord(m,k)),
                                          inner(n,m,20,10,k),2-2*pair(n,m,k))))
    print('PASS')
