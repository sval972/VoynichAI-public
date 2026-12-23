"""Exact one-sided planning examples. No external inputs."""
from fractions import Fraction as Q
from pathlib import Path
from functools import lru_cache
from math import comb
from itertools import product
import json,sys
half=Q(1,2)
@lru_cache(None)
def k(m):
    s=0
    for i in range(m,-1,-1):
        s+=comb(m,i)
        if 20*s>2**m:return i+1
@lru_cache(None)
def tail(n,i,p):
    a,b=p.numerator,p.denominator
    return Q(sum(comb(n,x)*a**x*(b-a)**(n-x) for x in range(i,n+1)),b**n)
def bins(n,p):
    return [comb(n,x)*p**x*(1-p)**(n-x) for x in range(n+1)]
def model(law,p):
    a=Q(9,10)
    delivery=(a*a if law not in ['ideal','ties'] else Q(1))*(a if law not in ['ideal','missing'] else Q(1))
    if law in ('ideal','missing','ties','both'):return delivery,p
    if law=='select':
        u,v=a*p,half*(1-p)
    else:
        x,y={'direct':(Q(19,20),Q(3,5)),'reverse':(Q(3,5),Q(19,20))}.get(law,(a,a))
        u,v=p*x*x+(1-p)*(1-y)**2,p*(1-x)**2+(1-p)*y*y
        if law=='copy':u,v=(4*u+half)/5,(4*v+half)/5
    return delivery*(u+v),u/(u+v)

# Conditional on count and probability, or independent integration over attrition.
def call(n,r,q):
    return sum(v*tail(m,k(m),q) for m,v in enumerate(bins(n,r)))
def alternative(n,r,q):
    # Exact integer sum over counts of positive, negative, lost.
    a=r*q;b=r-a;c=1-r
    from math import lcm
    D=lcm(a.denominator,b.denominator,c.denominator)
    x,y,z=[int(t*D) for t in (a,b,c)]
    return Q(sum(comb(n,i)*comb(n-i,j)*x**i*y**j*z**(n-i-j)
          for i in range(n+1) for j in range(n+1-i) if i>=k(i+j)),D**n)

def brute(law,p):
    # Exposure, tie, true coordinate difference, both ratings, and shared copy.
    q=Q(9,10);joint=[Q(),Q()]
    for t in [0,1]:
        for usable1,usable2,untied in product([0,1],repeat=3):
            z=p if t else 1-p
            for ok,x in zip((usable1,usable2,untied),(
                1 if law in ('ideal','ties') else q,1 if law in ('ideal','ties') else q,
                1 if law in ('ideal','missing') else q)):
                z*=x if ok else 1-x
            diff=((10+2*t-1)-10)*untied
            if not (usable1 and usable2 and diff):continue
            if law=='select':
                joint[t]+=z*(q if t else half);continue
            if law=='copy':
                for j in [0,1]:joint[j]+=z/10
                z*=Q(4,5)
            acc={'ideal':1,'ties':1,'missing':1,'both':1,'direct':(Q(19,20) if t else Q(3,5)),
                 'reverse':(Q(3,5) if t else Q(19,20))}.get(law,q)
            for i,j in product([-1,1],repeat=2):
                if diff*i==diff*j:joint[int(diff*i>0)]+=z*(acc if i==1 else 1-acc)*(acc if j==1 else 1-acc)
    return sum(joint),joint[1]/sum(joint)

def run():
    Z={'resolution':{},'laws':{},'loss':{}}
    for m in range(21):
        assert tail(m,k(m),half)<=Q(1,20)<tail(m,k(m)-1,half)
        Z['resolution'][m]=dict(k=k(m),floor=Q(1,2**m),size=tail(m,k(m),half))
        if m<=10:
            T=[sum(t) for t in product((0,1),repeat=m)]
            assert k(m)==min(i for i in range(m+2) if sum(t>=i for t in T)*20<=len(T))
        if m>=14:
            Z['loss'][m]=[[[max(0,x-d),min(x,m-d),k(m-d)] for d in range(m+1)] for x in range(m+1)]
    for law in ('ideal','missing','ties','both','symmetric','direct','reverse','select','copy'):
        table={}
        for pct in (50,60,70,75,80,90,100):
            p=Q(pct,100);r,u=model(law,p)
            assert (r,u)==brute(law,p)
            val={n:call(n,r,u) for n in range(14,21)}
            assert all(v==alternative(n,r,u) for n,v in val.items())
            table[pct]=dict(retained=r,conditional_positive=u,conditional=[tail(n,k(n),u) for n in range(21)],allocated=val)
        Z['laws'][law]=table
    # Book-wide common source, masks independent of the shared sign. Eligibility differs by branch.
    Z['book']={}
    for pct,t in Z['laws']['symmetric'].items():
        d=Q(729,1000)
        res={}
        for n in range(14,21):
            power=(4*t['allocated'][n]+half*tail(n,5,d))/5
            bycount=[]
            for m,(a,b) in enumerate(zip(bins(n,t['retained']),bins(n,d))):
                bycount.append((4*a*t['conditional'][m]+b*half*(m>=5))/(4*a+b))
            assert power==sum(w*(4*a+b)/5 for w,a,b in zip(bycount,bins(n,t['retained']),bins(n,d)))
            res[n]=[power,bycount]
        Z['book'][pct]=res
    return Z
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    z=run();p=Path(__file__).resolve().parents[1]/'reports/ink_stock/sign.json'
    raw=(json.dumps(z,default=str,sort_keys=True,separators=(',',':'))+'\n').encode()
    if sys.argv[1:]==['write']:
        with p.open('xb') as f:f.write(raw)
    else:assert sys.argv[1:]==['verify']
    assert p.read_bytes()==raw
    for m in range(14,21):
        print(m,k(m),*[round(float(u),5) for u in [tail(m,k(m),half),*(tail(m,k(m),Q(i,100)) for i in (70,75,80,90))]])
    for a,t in z['laws'].items():
        print(a,*[round(float(x),5) for x in [t[50]['retained'],t[50]['conditional_positive'],t[50]['conditional'][16],
             *(t[p]['allocated'][m] for p in (50,75) for m in (14,16,20))]])
    print('book',*[round(float(z['book'][p][m][0]),5) for p in (50,75) for m in (14,16,20)])
