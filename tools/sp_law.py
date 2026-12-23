"""Exact invented cut laws. No documents."""
from fractions import Fraction as F
from math import comb
from itertools import product,combinations
from collections import Counter

def law(a,b,k):
    return {F(h,a)-F(k-h,b):F(comb(a,h)*comb(b,k-h),comb(a+b,k))
            for h in range(max(k-b,0),min(k,a)+1)}

def var(a,b,k):
    p=F(k,a+b)
    return p*(1-p)*(a+b)**2/(a*b*(a+b-1))

def brute(a,b,k):
    c=Counter(F(len(set(t)&set(range(a))),a)-F(len(set(t)-set(range(a))),b)
              for t in combinations(range(a+b),k))
    return {x:F(n,sum(c.values())) for x,n in c.items()}

def prop(v,p):return p**sum(v)*(1-p)**(len(v)-sum(v))
def test():
    for a,b in product(range(1,9),range(1,6)):
        for k in range(a+b+1):
            P=law(a,b,k)
            assert P==brute(a,b,k) and sum(x*p for x,p in P.items())==0
            assert sum(x*x*p for x,p in P.items())==var(a,b,k)
    P,Q=law(2,3,2),law(2,2,3)
    delta=Counter()
    for x,p in P.items():
        for y,r in Q.items():delta[x-y]+=p*r
    rows=lambda n,k:[s for s in product([0,1],repeat=n) if sum(s)==k]
    D=lambda x:F(sum(x[:2]),2)-F(sum(x[2:]),len(x)-2)
    ref=Counter(D(x)-D(y) for x in rows(5,2) for y in rows(4,3))
    assert delta=={x:F(n,40) for x,n in ref.items()}
    assert sum(x*x*p for x,p in delta.items())==var(2,3,2)+var(2,2,3)
    assert sum((2*x)**2*p for x,p in P.items())==4*var(2,3,2)>2*var(2,3,2)
    result=[]
    for mode in range(4):
        mass=Counter();rate=Counter()
        for s in product([0,1],repeat=10):
            t=s[:1];u=s[1:]
            if mode==0:p=F(int(sum(s)==4),comb(10,4))
            else:
                p=sum(prop(t,F(i,5))*prop(u,F(4-i if mode==2 else i,5)) for i in (1,3))/2
                if mode==3 and sum(s)!=4:continue
            mass[s[0]]+=p;rate[s[0]]+=p*F(sum(u),9)
        if mode!=3:assert sum(mass.values())==1
        j,l=(rate[i]/mass[i] for i in (0,1))
        result.append([str(j),str(l),str(j-l)])
    assert [z[-1] for z in result]==['1/9','-1/6','1/6','1/9']
    return result
if __name__=='__main__':print(test())
