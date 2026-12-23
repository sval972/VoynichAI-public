"""Analytic and saved-value checks only, no source data or simulation."""
from pathlib import Path
from itertools import product
from fractions import Fraction as F
import math,json,statistics
from collections import defaultdict
P=Path(__file__).resolve().parents[1]/'reports/ordinal_preflight'

def categorical():
    prob=lambda j,x:F(3,40)+F(2,5)*(x==j%4)
    for j in range(4):
        p=[prob(j,x) for x in range(8)]
        assert sum(p)==1
        assert sum(t*t for t in p)==F(265,1000)
        for l in (j-1,j+1):
            assert sum(t*prob(l,x) for x,t in enumerate(p))==F(105,1000)
        for x,y in product(range(8),repeat=2):
            # Average over latent template state. Polynomial coefficients in adoption rate.
            c0=c1=c2=0
            for h,t in enumerate(p):
                u=(x==h)-p[x]
                v=(y==h)-p[y]
                c0+=t*p[x]*p[y]
                c1+=t*(u*p[y]+v*p[x])
                c2+=t*u*v
            assert c1==0 and c0+c2/10==p[x]*(F(9,10)*p[y]+F(1,10)*(x==y))

def drift(rows):
    # Original-minus-other equals 0.32 times the sample covariance of time.
    sums=defaultdict(list)
    for r in rows:
        m=len(r['pairs'])
        times=[(F(a[1],a[2]),F(b[1],b[2])) for a,b in r['pairs']]
        x,y=map(statistics.mean,zip(*times))
        z=F(8,25)*sum((a-x)*(b-y) for a,b in times)/(m-1)
        sums[r['sheet']].extend([z]*m)
    return statistics.mean(statistics.mean(g) for g in sums.values())

def audit():
    categorical()
    data=json.loads((P/'capacity.json').read_bytes())
    report=json.loads((P/'artificial.json').read_bytes())
    for w in ('IT','ZL'):
        rows=data[w]['layout']
        expected=dict(stationary=0,copy=.0735,template=.0735,drift=float(drift(rows)))
        d=report[w]
        n=[len(r['pairs']) for r in rows]
        assert math.prod(math.factorial(m) for m in n)==d['orders']
        assert math.prod(math.factorial(m)-1 for m in n)==d['change_each']
        assert math.prod(sum((-1)**i*math.comb(m,i)*math.factorial(m-i) for i in range(m+1)) for m in n)==d['deranged']
        assert sum(m*m for m in n)-sum(n)==d['other_edges']
        values={}
        for law,e in expected.items():
            draws=json.loads((P/f'{w}-{law}.json').read_bytes())
            s=d['control'][law]
            assert len(draws)==20 and abs(s['expected']-e)<1e-12
            assert all(abs(a-b-c)<1e-12 and abs(e-t)<1e-12 for a,b,c,t in draws)
            v=values[law]=[a-b for a,b,c,t in draws]
            assert abs(sum(v)/20-s['mean'])<1e-12 and abs(statistics.stdev(v)-s['sd'])<1e-12
            assert s['positive']==sum(u>0 for u in v)
        for law in ('stationary','template','drift'):
            for field,f in [('signed',float),('absolute',abs)]:
                counts=[0,0,0]
                for x,y in product(values['copy'],values[law]):
                    counts[1+(f(x)<f(y))-(f(x)>f(y))]+=1
                assert counts==d['control'][law][field]
        print(w,'PASS, exact drift expectation',expected['drift'])
if __name__=='__main__':
    assert __debug__
    audit()
