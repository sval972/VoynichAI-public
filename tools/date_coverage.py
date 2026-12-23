"""H. Enumerate the full discrete observation experiment, without draws."""
from fractions import Fraction as Q
from itertools import product
from decimal import Decimal as D, localcontext
from math import fsum, erfc, sqrt
from functools import lru_cache
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from date_regions import GRID, SHAPES, model, need, brute, regions, LEVELS, METHODS, row, run
PI=D('3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628034825342117068')
UNIT=10**500


def gaussian_tail(n,v,d):
    # Q(n/(2 sqrt(v))) for positive odd n. Stable even for very small tails.
    with localcontext() as ctx:
        ctx.prec=d
        x=D(n)/(2*D(v).sqrt())
        phi=(-x*x/2).exp()/(2*PI).sqrt()
        if x<4:
            # (Phi(x)-1/2)/phi(x) = x + x^3/3 + x^5/(3*5) + ...
            term=tot=x
            for j in range(1,240):
                term*=x*x/(2*j+1)
                tot+=term
            return D('.5')-tot*phi
        den=x
        for j in range(320,0,-1):
            den=x+j/den
        return phi/den


@lru_cache(None)
def tail(n,v):
    with localcontext() as c:
        c.prec=40
        p=+gaussian_tail(n,v,65)
        need(+gaussian_tail(n,v,84)==p)
    a,b=p.as_integer_ratio()
    need(0<a<b and UNIT%b==0)
    f=erfc(n/sqrt(8*v))*.5
    if f>1e-280:
        need(abs(float(p)/f-1)<1e-12)
    return a*(UNIT//b)


@lru_cache(None)
def observation(mean,v):
    cs=[0]
    for k in range(100):
        n=2*(k-mean)+1
        x=tail(abs(n),v)
        cs.append(UNIT-x if n>0 else x)
    cs.append(UNIT)
    a=[q-p for p,q in zip(cs,cs[1:])]
    need(min(a)>0 and sum(a)==UNIT)
    return a


def laws(shape,s,step):
    return [observation(m,s*s+r*r) for m,r in (model(shape,t,step) for t in GRID)]


def analyze(matrix,prior):
    n=len(prior)
    scale=sum(matrix[0])
    need(all(sum(v)==scale for v in matrix))
    buckets={(q,k):[] for q in LEVELS for k in (*METHODS,'hull')}
    for vec in zip(*matrix,strict=True):
        w=[a*b for a,b in zip(vec,prior)]
        z=sum(w)
        for q in LEVELS:
            ans=regions(w,q)
            hp=ans['density'][0]
            ans['hull']=[tuple(range(hp[0],hp[-1]+1))]
            for k,sets in ans.items():
                chosen=sets[0]
                mass=sum(w[t] for t in chosen)
                need(100*mass>=q*z)
                buckets[q,k].append((set(chosen),len(chosen),chosen[-1]-chosen[0]+1,z,mass))
    out={}
    for key,parts in buckets.items():
        pred=sum(x[4] for x in parts)
        totals=[]
        for t,v in enumerate(matrix):
            covered=sum(b for b,(ix,*_) in zip(v,parts) if t in ix)
            width=sum(b*r[1] for b,r in zip(v,parts))
            hull=sum(b*r[2] for b,r in zip(v,parts))
            missing=fsum((b/scale)*((z-a)/z) for b,(_,_,_,z,a) in zip(v,parts))
            totals.append((covered,width,hull,missing))
        need(pred==sum(p*r[0] for p,r in zip(prior,totals)))
        out[key]=(totals,pred/(scale*sum(prior)))
    return out


def tests():
    # Direct joint enumeration for distinct tiny probability tables.
    for matrix in ([[7,2,1],[1,3,6],[2,4,4]], [[1,1]]*4, [[1,6],[6,1]]):
        n=len(matrix)
        for p in ([1]*n,list(range(1,n+1))):
            results=analyze(matrix,p)
            for (q,k),(records,avg) in results.items():
                z=0
                for t,r in enumerate(matrix):
                    hits=0
                    for y,lik in enumerate(r):
                        w=[e[y]*a for e,a in zip(matrix,p)]
                        a=brute(w,q)['density' if k=='hull' else k][0]
                        hits+=lik*((a[0]<=t<=a[-1]) if k=='hull' else t in a)
                    need(hits==records[t][0])
                    z+=p[t]*hits
                need(float(Q(z,sum(p)*sum(matrix[0])))==avg)
    for s in (2,5):
        for v in [s*s+1,s*s+16]:
            for m in range(51):
                need(observation(m,v)==observation(100-m,v)[::-1])


def compute():
    fixed=['shape\ts\tstep\tanalysis\tlevel\tmethod\tt\tcoverage\tmean_count\tmean_hull_count\tmean_omitted_mass']
    means=['shape\ts\tstep\tanalysis\tgenerating\tlevel\tmethod\tcoverage\tposterior_mass\tmean_count\tmean_hull_count\tmin_fixed\tmax_fixed\tlow_years']
    priors={'uniform':[1]*101,'ramp':list(range(1,102))}
    for shape,s,step in product(SHAPES[:3],(2,5),(0,1)):
        likelihood=laws(shape,s,step)
        for a,p in priors.items():
            items=analyze(likelihood,p)
            for (q,k),(facts,posterior) in items.items():
                probs=[c/UNIT for c,_,_,_ in facts]
                if k=='hull':
                    need(all(f[0]>=g[0] for f,g in zip(facts,items[q,'density'][0])))
                for t,(x,c,h,m) in enumerate(facts):
                    fixed.append(row(shape,s,step,a,q,k,t,x/UNIT,c/UNIT,h/UNIT,m))
                for gen,g in priors.items():
                    num=[sum(x*r[i] for x,r in zip(g,facts)) for i in range(3)]
                    cov,width,hull=(x/(UNIT*sum(g)) for x in num)
                    mean_mass=1-fsum(x*r[3] for x,r in zip(g,facts))/sum(g)
                    if a==gen:
                        need(cov==posterior and abs(mean_mass-cov)<1e-13 and cov>=q/100)
                    means.append(row(shape,s,step,a,gen,q,k,cov,mean_mass,width,hull,min(probs),max(probs),
                                     sum(100*x<q*UNIT for x,_,_,_ in facts)))
    return {'coverage.tsv':means,'years.tsv':fixed}


if __name__=='__main__':
    run(compute,tests)
