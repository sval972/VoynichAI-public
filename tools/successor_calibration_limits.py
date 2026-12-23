"""Published E1833, E2244, E2245 scalars and inventions only."""
from fractions import Fraction as F
from itertools import product
from math import log2,log,exp


def bounds():
    # 2 atanh(1/3) = ln 2. Bound the positive remainder by a geometric series.
    m=20
    ln2hi=sum(F(2,(2*j+1)*3**(2*j+1)) for j in range(m))+F(9,4*3**(2*m+1))
    assert ln2hi>F.from_float(log(2))
    for name,n,g,h,d,u,gap,loss,delta in [
        ('ZL',937,36,93,87,174,'0.123455','0.079949','0.084024'),
        ('IT',2855,43,381,342,456,'0.201869','0.265747','0.013578')]:
        # One full last decimal of protection, including truncation.
        low=F(gap)-F(1,10**6)
        safe=2*low**2/ln2hi
        print(name,'miss known/unknown, tied hit, distinct',n-h-u,u,h-d,d)
        print('raw hit fraction, pivot, guaranteed bits (floor), displayed loss ALT/SHAM',
              h/n,float(-4*low),safe*10**7//1/10**7,loss,float(F(loss)+F(delta)))
        assert 0<safe<F(loss)<F(loss)+F(delta) and d<=h<=n-u
    assert 225<=228 and 2137<=490597
    for n,k in [(11705,3104),(625529,7793),(2664,1098),(3120,108)]:
        print('E2244 pooled',n,k,k/n)
    assert 11705+625529>=490597 and 2664+3120>=2*2137
    for n,f,x,y,d in [(4968,3254,1004,31,28),(5023,3342,972,30,24)]:
        assert n==679+f+x+y and d<=y
        print('E2245 successor, unfamiliar, supported, differing',n-679,x+y,y,d)


def gains(B,A,S,t):
    n=sum(A)
    assert sum(S)==n and n>0 and sum(B)==1 and min(B)>0
    union=[i for i in range(len(B)) if A[i] or S[i]]
    b=sum(B[i] for i in union)
    p=(n+25*b)/(n+25)
    z=t in union
    binary=p/b if z else (1-p)/(1-b)
    ratios=[]
    for X in (A,S):
        full=[(x+25*q)/(n+25) for x,q in zip(X,B)]
        assert sum(full)==1 and sum(full[i] for i in union)==p
        cond=full[t]/B[t]/binary
        if not z:
            assert cond==1
        for v in (F(1,10),F(1,2),F(97,100)):
            adjusted=[q*(v/p if i in union else (1-v)/(1-p)) for i,q in enumerate(full)]
            assert sum(adjusted)==1
            assert adjusted[t]/B[t]==cond*(v/b if z else (1-v)/(1-b))
        ratios.append((full[t]/B[t],cond))
    assert ratios[0][0]/ratios[1][0]==ratios[0][1]/ratios[1][1]
    return ratios,p-int(z),p,z


def toys():
    A,S=[1,1,0,0],[1,1,0,0]
    # Two equal-weight queries, one hit and one miss. Positive BASE mass for UNK.
    def worlds(k):
        def B(x):
            # Empty layout cell. Role counts 3,x-1,34-x,0 plus one each.
            return [F(4,40),F(x,40),F(35-x,40),F(1,40)]
        x=gains(B(k),A,S,0)
        y=gains(B(13-k),A,S,3)
        return (x[0][0][0]*y[0][0][0],x[1]+y[1],x[0][0][1],x[2]+y[2])
    l,r=worlds(3),worlds(10)
    assert l[:2]==r[:2] and l[3]==r[3] and l[2]<1<r[2]
    print('same full product, summed event gap, hit conditional ratios',*l[:2],l[2],r[2])
    count=0
    for i,j in product(range(5),repeat=2):
        for t in range(4):
            g,gap,p,h=gains([F(1,10),F(1,5),F(2,5),F(3,10)],[i,4-i,0,0],[0,j,4-j,0],t)
            assert (g[0][0]!=g[1][0])<=h
            count+=1
    # One large and two small groups with unequal natural weights.
    groups=[[(.25,0),(.9,1)],[(.55,1)],[(.08,0)]*7+[(.18,1)]]
    def mean(f):
        return sum(sum(f(p,z) for p,z in v)/len(v) for v in groups)/len(groups)
    g=mean(lambda p,z:p-z)
    def change(p,z):
        u=exp(-4*g)
        return log2((u**z)/(1-p+p*u))
    assert mean(change)>=2*g*g/log(2)
    print(count,'recalibration fixtures passed')


if __name__=='__main__':
    assert __debug__
    toys()
    bounds()
