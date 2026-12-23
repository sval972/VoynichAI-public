"""Independent checks of reported cut points and upward bounds, only integers."""
from fractions import Fraction as F
from math import comb

# Constants in the report. In each list W alternative comes first.
limits = {101:(F(3836288326710613,5629499534213120), F(7995467319777481,11258999068426240)),
          124:(F(1067138383806147,1407374883553280), F(8815569224082991,11258999068426240))}
cuts = {101: ((6,13,"4.1884103459","0.6763624437","0.6081062132"),
              (6,7,"3.7713224302","0.8850343167","0.6255247829")),
        124: ((5,11,"3.3846971134","0.1794460484","0.6873021050"),
              (9,12,"3.0308417158","0.4782604137","0.7017194815")),
        396: ((21,32,"0.3488875478","0.8363974163","0.9866926667"),
              (18,32,"0.3541476541","0.9085371449","0.9860156219"))}


def exact_chords(reverse):
    # No rounding. Grid coordinate is probability of the null.
    # Keep common denominator 2048 * (2048*200)^step for interpolation.
    d=2048
    v=[max(d-4*k,0) for k in range(d+1)]
    den=d
    def pull(null,alt):
        mass=null+alt
        lo=d*null//mass
        if lo==d:
            return 0
        return mass*v[lo]+(d*null-lo*mass)*(v[lo+1]-v[lo])
    for step in range(1,125):
        result=[]
        for k in range(d+1):
            best=0
            for w in (15,41):
                b,a=(w,28) if reverse else (28,w)
                best=max(best,pull(k*b,(d-k)*a)+pull(k*(200-b),(d-k)*(200-a)))
            result.append(best)
        v=result
        den*=d*200
        assert (v[0],v[-1])==(den,0)
        if step in limits:
            bound=limits[step][reverse]
            error=bound-(F(3,20)+F(2*v[1024],den))
            assert 0 <= error <= F(2*step,2**52)
            assert bound < F(4,5)


def fixed(n,reverse):
    # No sorting. Direct LR threshold on individual binary sequences.
    i0,j0,lr,rand,power=cuts[n][reverse]
    left=n//2
    right=n-left
    def sequence(i,j):
        w=15**i*185**(left-i)*41**j*159**(right-j)
        a=28**(i+j)*172**(n-i-j)
        return (a,w) if reverse else (w,a)
    top,base=sequence(i0,j0)
    yes=no=tie_yes=tie_no=0
    for i in range(left+1):
        for j in range(right+1):
            mult=comb(left,i)*comb(right,j)
            p,b=sequence(i,j)
            if p*base > b*top:
                yes+=mult*p
                no+=mult*b
            if p*base == b*top:
                tie_yes+=mult*p
                tie_no+=mult*b
    den=200**n
    gamma=F(den-20*no,20*tie_no)
    assert 0 <= gamma <= 1
    for target,actual in ((lr,F(top,base)),(rand,gamma),(power,(yes+gamma*tie_yes)/den)):
        assert abs(actual-F(target))<=F(1,2*10**10)


if __name__=="__main__":
    assert __debug__
    for rev in (False,True):
        exact_chords(rev)
        for n in cuts:
            fixed(n,rev)
    print("four interpolation bounds and six fixed designs verified")
