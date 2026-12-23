"""Second arithmetic route and finite inventions. No imports from producer."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product, combinations
from math import prod


def log_bounds(x):
    # -log(1-z), where z=1-1/x. Term-ratio upper bound z.
    assert Q(1)<=x<=Q(2)
    z=1-1/x
    s=sum(z**i/i for i in range(1,85))
    return s,s+z**85/(85*(1-z))


def higher(x,b):
    m=x.numerator.bit_length()-x.denominator.bit_length()
    if x<2**m:
        m-=1
    assert m>=0
    lo,hi=log_bounds(x/2**m)
    a,h=log_bounds(Q(2))
    if lo>(b-m)*(h if b>=m else a):
        return True
    assert hi<(b-m)*(a if b>=m else h)
    return False


def numbers():
    for w,b,u,eps,maxk,caps,sens in [
        (210,'33.943613','4.52285e-18','1e-23',2,
         (15766682210,3970728171191,25075336592928),('6.34250','6.34251')),
        (799,'102.495826','4.01474e-47','1e-52',6,
         (230,479217572,61238116240),('435447311','435447312')),
        (460,'102.495826','4.01474e-47','1e-52',6,
         (133,363779485,50959536463),('755656939','755656940'))]:
        scale=(1+w)*Q(u)
        for k,c in enumerate(caps,1):
            assert higher(Q(c,10**15)**k/scale,Q(b))
            assert not higher(Q(c-1,10**15)**k/scale,Q(b))
        assert higher(Q(1,100)**maxk/scale,Q(b))
        assert not higher(Q(1,100)**(maxk+1)/scale,Q(b))
        for j,s in enumerate(sens):
            enlarged=Q(s)*(Q(u)-Q(eps))+Q(eps)
            assert higher(1/((w+1)*10000*enlarged),Q(b))==(j==0)
    # Independent upper bound using a rational tangent close to the maximum.
    a,h=log_bounds(Q(2))
    f=log_bounds(Q('1.4427'))[1]+max((p-Q('.4427'))/Q('1.4427')-p*a for p in (0,1))
    assert (Q('42.840703')-Q('33.943613'))*a>103*f
    assert (Q('132.778868')-Q('102.495826'))*a>351*f


def check_mass(mass):
    # Uniform multiplicities are integers. Evaluate Q and all upper thresholds.
    a,z=min(mass),max(mass)
    assert set(mass)==set(range(a,z+1))
    q={i:mass[i]*2**i for i in mass}
    assert all(q[i]**2>=q[i-1]*q[i+1] for i in range(a+1,z))
    norm=sum(q.values())
    cases=0
    for t in range(a,z+1):
        if norm*t<sum(i*p for i,p in q.items()):
            continue
        u=Q(sum(mass[i] for i in mass if i>=t),sum(mass.values()))
        ratio=Q(2**t*sum(mass.values()),norm)
        tail=Q(sum(v for i,v in q.items() if i>=t),norm)
        assert Q(q[t],norm)<=u*ratio<=tail
        bound=(z-a+1)*Q(q[t],norm)
        if t==z:
            assert tail<=bound
        else:
            # Independent rational tilt with moment <= the claimed bound,
            # using the local ratio making t a mode, no mean solve.
            s=max(Q(1),Q(q[t-1],q[t]) if t>a else Q(1))
            moment=sum(v*s**(i-t) for i,v in q.items())/norm
            assert tail<=moment<=bound
        cases+=1
    return cases


def invented():
    total=0
    for n in range(8):
        for y,k in product(range(n+1),repeat=2):
            weights=Counter(sum(i<y for i in pick) for pick in combinations(range(n),k))
            total+=check_mass(weights)
            total+=check_mass({v+7:p for v,p in weights.items()})
    # Test integer mean lemma without solving a polynomial. Plateau equality.
    count=0
    for n in range(1,7):
        for row in product(range(1,6),repeat=n):
            if any(b*b<a*c for a,b,c in zip(row,row[1:],row[2:])):
                continue
            t,r=divmod(sum(i*p for i,p in enumerate(row)),sum(row))
            if not r:
                assert n*row[t]>=sum(row)
                assert (n*row[t]==sum(row))==(len(set(row))==1)
                count+=1
    # A gap at integer mean, and a well-supported t below the doubled mean.
    assert (0+2)//2==1 and 1 not in {0,2}
    # Gapped Q weights at 0,4,10. P is proportional to 2^-x Q.
    assert 4+10*100<4*400 and 11*(1+Q(100,64))<101
    # Below-mean t where even the uniform-tail bound fails.
    from math import comb
    n,t=60,1
    q=[comb(n,i)*2**i for i in range(n+1)]
    assert t<2*n/3 and sum(q[t:])>(n+1)*q[t]
    assert sum(q[t:])>(n+1)*2**t*(2**n-1)
    # Equal blocks, and a chain. Exact doubled one-mark marginals.
    for dep in ('pair','chain'):
        choices=product(range(3),repeat=3 if dep=='pair' else 7)
        paths=[([int(d>0) for d in x for _ in range(2)] if dep=='pair' else
                [int(a+b<=2) for a,b in zip(x,x[1:])]) for x in choices]
        assert all(3*sum(col)==2*len(paths) for col in zip(*paths))
        for t in (4,5,6):
            tail=Q(sum(sum(x)>=t for x in paths),len(paths))
            uniform=Q(sum(comb(6,i) for i in range(t,7)),64)
            bound=7*uniform*Q(64*2**t,3**6)
            assert tail**2<=bound
            for s in map(Q,(1,2,4,8,16)):
                assert tail**2<=((1+2*s)/3)**6/s**t
    print('thresholds',total,'integer means',count)


if __name__=='__main__':
    assert __debug__
    numbers()
    invented()
