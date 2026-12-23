"""No inputs. Outward bounds from printed TRAIN decimals and certified calculus."""
from fractions import Fraction as F
from math import ceil


def ln(x):
    assert type(x) is F and 1<=x<=2
    t=(x-1)/(x+1)
    s=2*sum(t**i/i for i in range(1,48,2))
    return s,s+2*t**49/(49*(1-t*t))


L,H=ln(F(2))
R,S=ln(F(3,2))
D=F(2,10**6)
CASES={'ZL':('42.840705','33.943611',420,94),
       'IT':('132.778870','102.495824',1598,273)}


def majorant(a,x0,x1,b):
    # q(p)=(1+p)(1+2p)*derivative of g-af. Upward quadratic.
    c0=a*L-S
    c1=a*H-R
    def q(p,c):
        return 1-a*(1+2*p)+c*(1+p)*(1+2*p)
    assert 0<c0<c1 and 0<x0<x1<1
    assert q(0,c0)>0 and q(x0,c0)>0>q(x1,c1)
    # Second stationary point, if interior, is a minimum. End values are 0.
    assert b>=0 and ln(1+2*x1)[1]-(1+a)*ln(1+x0)[0]+c1*x1<=b
    return a,b


def inputs(which):
    d,b,slots,strata=CASES[which]
    d,b=F(d),F(b)
    return d-D,(d-b-2*D)*L,(d-b+2*D)*H,slots//2,strata


def width():
    # The maximum of f is at 1/log(2)-1 and equals -log(log 2)-1+log 2.
    maxf=ln(1/L)[1]-1+H
    mins=[max(strata,ceil(lo/maxf)) for _,lo,_,_,strata in map(inputs,CASES)]
    assert mins==[104,352]
    pairs=[(z,i) for z in range(mins[0],211) for i in range(mins[1],800)
           if 2*(z+1)+2*(i+1)==1132]
    assert min(pairs)==(104,460) and max(pairs)==(210,354)
    return {w:max(pair[j] for pair in pairs) for j,w in enumerate(CASES)}


def up(q,n):
    a=ceil(q*10**n)
    return ('-' if a<0 else '')+str(abs(a)//10**n)+'.'+str(abs(a)%10**n).zfill(n)


def exp_cap(t):
    # For negative t, reciprocal of a lower sum for exp(-t).
    assert t<0
    x=F((-t*10**16)//1,10**16)
    term=s=F(1)
    for j in range(1,96):
        term*=x/j
        s+=term
    return 1/s


def limits():
    lines=[majorant(*map(F,row)) for row in [
        ('1.586','.11606914','.11606915','.005312'),
        ('1.627','.10127660','.10127661','.004171'),
        ('1.32','.21147243','.21147244','.015411')]]
    m=width()
    for which in CASES:
        d,_,h,slots,_=inputs(which)
        old=(1-R)*h/(1-H)-d*R
        for name,total,a,b in [('old',None,None,None),
             ('slots',slots,*lines[which=='IT']),
             ('audit',m[which],*lines[0 if which=='ZL' else 2])]:
            t=old if a is None else a*h+b*total-d*R
            caps=[exp_cap(t/k) for k in (1,2,3)]
            assert [q<F(1,100) for q in caps]==(
                [True,False,False] if which=='ZL' else [True,True,name!='old'])
            print(which,name,total,up(t,7),*(up(q,12) for q in caps))
    # Even the smallest allowed count need not give a decisive affine certificate.
    _,lo,hi,_,_=inputs('ZL')
    p,q=F('0.40'),F('0.41')
    assert 104*(ln(1+p)[1]-p*L)<lo and 104*(ln(1+q)[0]-q*H)>hi
    gmin=ln((1+2*p)/(1+p))[0]-q*S
    # exp(-9) > .01^2 because 2 log 100 >9.
    assert 104*gmin-(F(CASES['ZL'][0])+D)*S>-9
    assert 2*(6*L+ln(F(100,64))[0])>9


def line_lower():
    # Deliberately allow a full last displayed unit each way.
    pz,pi=F('0.007246'),F('0.00003606')
    assert pi+F('0.00000001')<pz-F('0.000001')
    # Confirm powers of 2 from below by rational integer comparisons.
    def certify(beta,t):
        assert t**beta.denominator < 2**beta.numerator
        return t
    z=(pz-F('0.000001'))/3*certify(F('4.845'),F('28.73'))
    i=(pi-F('0.00000001'))/4*certify(F('8.678'),F('409'))
    assert i<F(1,100)<z
    print('line lower ZL IT',z,i, float(z),float(i))


if __name__=='__main__':
    assert __debug__
    limits()
    line_lower()
