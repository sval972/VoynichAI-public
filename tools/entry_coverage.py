"""X. Exact illustrative planning, no project observations."""
from fractions import Fraction as Q
from math import comb,ceil,log,exp
from itertools import product

def cutoff(n):
    weight=41**n;tail=0;den=50**n
    for j in range(n,-1,-1):
        if 20*(tail+weight)>den:return j+1,Q(tail,den)
        tail+=weight
        weight,r=divmod(weight*j*9,41*(n-j+1))
        assert not r

def upper(n,k,a,b):
    # direct binomial masses in decreasing number of agreements
    return Q(sum(comb(n,i)*a**(n-i)*(b-a)**i for i in range(n-k+1)),b**n)

def check():
    for n in range(1,10):
        for k in range(n+2):
            assert upper(n,k,41,50)==sum(Q(41**sum(v)*9**(n-sum(v)),50**n)
                                        for v in product(range(2),repeat=n) if sum(v)>=k)
    n=3000
    k,p=cutoff(n)
    assert p==upper(n,k,41,50)<=Q(1,20)<upper(n,k-1,41,50)
    power=upper(n,k,21,25)
    print(n,k,float(p),float(power))
    assert power>=Q(4,5)
    need=ceil(log(20)/(2*.01**2))
    assert exp(-2*need*.01**2)<=.05<exp(-2*(need-1)*.01**2)
    print('Hoeffding at .83',need)
if __name__=='__main__':check()
