"""G. Independent direct quadrature on invented shared reference offsets."""
from math import sqrt,exp,fsum,pi,log
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from date_regions import GRID,need,run,row


def norm(a):
    m=max(a)
    vals=[exp(x-m) for x in a]
    return [x/fsum(vals) for x in vals]


def dist(a,b):
    return fsum(abs(x-y) for x,y in zip(a,b))/2


def curves(z,s,r):
    v=1/fsum(1/e**2 for e in s)
    mean=v*fsum(y/e**2 for y,e in zip(z,s))
    scatter=fsum(((y-mean)/e)**2 for y,e in zip(z,s))
    common=[]
    separate=[]
    worst=0
    for t in GRID:
        pooled=-.5*(scatter+(t-mean)**2/(v+r*r)+log(1+r*r/v))
        common.append(pooled)
        separate.append(-.5*fsum((t-y)**2/(e*e+r*r) for y,e in zip(z,s)))
        if r:
            mu=(mean-t)*r*r/(v+r*r)
            sd=sqrt(v*r*r/(v+r*r))
            # Direct product with prior for offset. Integrate a likelihood
            # ratio to avoid underflow at distant t. No fitted normalizer.
            def ratio(k):
                x=mu+sd*k/32
                val=-.5*((x/r)**2+fsum(((y-t-x)/e)**2 for y,e in zip(z,s)))
                return exp(val-pooled)*(.5 if abs(k)==320 else 1)
            test=fsum(ratio(k) for k in range(-320,321))*sd/(32*r*sqrt(2*pi))
        else:
            test=exp(separate[-1]-pooled)
        worst=max(worst,abs(test-1))
    need(worst<1e-11)
    return mean,v,common,separate,worst


def tests():
    u,v,a,b,e=curves([50,50],[2,2],2)
    need(u==50 and v==2 and dist(norm(a),norm(b))>.01)
    need(abs(a[50]-a[51]-1/12)<1e-12)
    need(abs(b[50]-b[51]-1/8)<1e-12)


def compute():
    out=['n\talternating\tshift\tref_sd\tprior\tmean\tind_var\tshared_var\tind_offset_var\tind_offset_mean\tTV_ind_offset\tTV_prior_repeat_only\tTV_both\tquad_error']
    for n,alt,shift,r in product((2,4),(0,1),(0,4),(0,1,2,6)):
        z=[50]*(n-1)+[50+shift]
        s=[2,4]*int(n/2) if alt else [2]*n
        mean,v,a,b,worst=curves(z,s,r)
        iv=1/fsum(1/(r*r+e*e) for e in s)
        im=iv*fsum(y/(r*r+e*e) for y,e in zip(z,s))
        for prior in ('uniform','ramp'):
            p=[0 if prior=='uniform' else log(t+1) for t in GRID]
            def calc(l,k):
                return norm([x+k*y for x,y in zip(l,p)])
            base=calc(a,1)
            vals=[dist(base,c) for c in (calc(b,1),calc(a,n),calc(b,n))]
            need((vals[0]<1e-11)==(r==0))
            need((vals[1]<1e-11)==(prior=='uniform'))
            need((vals[2]<1e-11)==(prior=='uniform' and r==0))
            out.append(row(n,alt,shift,r,prior,mean,v,v+r*r,iv,im,*vals,worst))
    return {'shared.tsv':out}


if __name__=='__main__':
    run(compute,tests)
