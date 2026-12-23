"""Missingness from the capacity freeze only. No scores or coordinate input."""
from fractions import Fraction as F
from itertools import permutations,product
from pathlib import Path
import json,hashlib

def bounds(rows):
    # triples are n measured, u unknown, and total credit of n. Unknown need not belong.
    rows=[(n,u,s) for n,u,s in rows if n+u]
    low=sum(F(s,n+u) for n,u,s in rows)/len(rows)
    high=sum(F(s+u,n+u) for n,u,s in rows)/len(rows)
    return low,high

def tests():
    # Every achieved aggregate in the unconstrained loss model. Include optional sheet.
    for n,u,w in product((1,2,3),range(4),range(4)):
        for v in range(2*n+1):
            s=F(v,2)
            possible=set()
            for trial in product((None,0,F(1,2),1),repeat=u+w):
                allmeans=[]
                for i,j,k in [(n,s,trial[:u]),(0,0,trial[u:])]:
                    counted=[x for x in k if x is not None]
                    if i+len(counted):allmeans.append(F(j+sum(counted),i+len(counted)))
                possible.add(sum(allmeans)/len(allmeans))
            assert (min(possible),max(possible))==bounds([(n,u,s),(0,w,0)])
    orders={tuple(a>b for a in (p,q) for b in (r,s)) for p,q,r,s in permutations(range(4))}
    assert len(orders)==14 and (1,0,0,1) not in orders
    # A missing kept site cannot be in both classes against two mapped omissions.
    compatible=[sum(x==y for y in ('within','between')) for x in ('within','between',None)]
    assert max(compatible)==1
    # With known membership, one missing kept site against high and low retained omissions.
    t={tuple((x>y)+F(x==y,2) for y in (-1,1)) for x in range(-2,3)}
    assert (0,1) not in t and (0,0) in t and (1,1) in t
    print('PASS optional strata extrema, shared sites and incompatible class enumeration')

def capacity():
    p=Path(__file__).resolve().parents[1]/'reports/trace_separation/capacity.json'
    raw=p.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='22380a78e0926f1b2c0103b5b07914835966c7fd9ca538bf63977e347d65da91'
    x=json.loads(raw)
    def jobs(v):return v.get('eligible',0),v.get('unknown',0)
    t=[jobs(v) for v in x['by_sheet'].values()]
    assert all(not v.get('missing') and not v.get('incompatible') for v in x['by_sheet'].values())
    n,u=map(sum,zip(*t))
    assert (n,u)==jobs(x['comparisons'])==(935,656)
    print('All edges',n+u,'known',n,'outer unknown fraction',float(F(u,n+u)))
    print('coverage sheets',sum(a>0 for a,b in t),'at most',sum(a+b>0 for a,b in t))
    for name,values in [('supported',[(a,b) for a,b in t if a]),('all',t)]:
        w=sum(F(b,a+b) for a,b in values if a+b)/sum(a+b>0 for a,b in values)
        print(name,'max interval width',str(w),float(w),'weight retained',float(1-w))
        for rate in (F(1,2),F(13,20),F(1)):
            print('hypothetical constant',float(rate),[float(z) for z in bounds([(a,b,a*rate) for a,b in values])])
    q=[jobs(v) for k,v in x['by_sheet'].items() if k.startswith('q20-')]
    print('gathering',list(map(sum,zip(*q))))
if __name__=='__main__':
    assert __debug__
    tests()
    capacity()
