"""Ideal planning and two binary width examples. Inventions only."""
from fractions import Fraction as F
from itertools import product
from math import comb
from collections import Counter

def best(n):
    # Tail strictly above k plus a fraction of the atom k.
    size = 2**n
    above = power = 0
    for k in range(n,-1,-1):
        a = comb(n,k)
        b = a*3**k*2**(n-k)
        if 20*(above+a)>=size:
            r = F(size-20*above,20*a)
            assert 0<=r<=1 and F(above+r*a,size)==F(1,20)
            return k,r,F(power+r*b,5**n)
        above+=a
        power+=b
    raise ValueError

def minimum():
    # Independently convolve success/failure probabilities, trim lower tail.
    a=b=[1]
    for n in range(500):
        while_mass = 19*2**n
        remain = 5**n
        for k,(x,y) in enumerate(zip(a,b)):
            if while_mass<=20*x:
                remain-=F(while_mass*y,20*x)
                break
            remain-=y
            while_mass-=20*x
        p=F(remain,5**n)
        assert p==best(n)[2]
        if p>=F(4,5):
            return n
        a=[i+j for i,j in zip([0]+a,a+[0])]
        b=[3*i+2*j for i,j in zip([0]+b,b+[0])]
    raise ValueError

def examples():
    # 0 short, 1 long. Three observations left, right and farther.
    shared,local=Counter(),Counter()
    for z,l,r,t in product(range(2),repeat=4):
        shared[l,r,t]+=F(1,2)*F(3**sum(x==z for x in (l,r,t)),4**3)
    for l,r,t in product(range(2),repeat=3):
        local[l,r,t]=F(1,2)*F(5 if r==l else 3,8)*F(1,2)
    assert sum(shared.values())==sum(local.values())==1
    def marginal(d):
        return {(l,r):sum(d[l,r,t] for t in (0,1)) for l,r in product(range(2),repeat=2)}
    m=marginal(shared)
    assert m==marginal(local) and list(m.values())==[F(i,16) for i in (5,3,3,5)]
    signs=Counter()
    for (l,r),(u,v) in product(m,repeat=2):
        signs[(l-u,r-v)]+=m[l,r]*m[u,v]
    win=signs[1,1]+signs[-1,-1]
    loss=signs[1,-1]+signs[-1,1]
    assert (win,loss,1-win-loss)==(F(25,128),F(9,128),F(94,128))
    for name,d in [('shared',shared),('local',local)]:
        print(name,'third agrees with left',sum(p for (l,r,t),p in d.items() if l==t))
    # Even this entire joint table can be generated using only observed past plus noise.
    for (l,r,t),p in shared.items():
        assert p==m[l,r]*F((7 if t==l else 3) if l==r else 5,10)
    print('sign table',[[str(signs[i,j]) for j in range(-1,2)] for i in range(-1,2)], 'concordance',win/(win+loss))

if __name__=='__main__':
    assert __debug__
    n=minimum()
    for v in (n-1,n):
        k,r,p=best(v)
        print(v,k,float(r),float(p))
    examples()
