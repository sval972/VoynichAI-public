"""Invented populations and joint events only. Exact finite checks."""
from itertools import product,combinations
from fractions import Fraction as Q
from math import comb,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from date_regions import row,need,run


def miss(n,k,s):
    ans=Q(comb(n-k,s),comb(n,s))
    # A direct count on labelled units, independent of the quotient.
    count=sum(all(i>=k for i in members) for members in combinations(range(n),s))
    need(ans==Q(count,comb(n,s)))
    return ans


def tests():
    q=Q(19,20)
    # Four disjoint misses, one common miss, two independent pairs, iid.
    for scheme in ('disjoint','common','two','iid'):
        sample={'disjoint':1,'common':1,'two':2,'iid':4}[scheme]
        totals=[0]*5
        for labels in product(range(20),repeat=sample):
            ix={'disjoint':[0]*4,'common':[0]*4,'two':[0,0,1,1],'iid':range(4)}[scheme]
            hit=[labels[j]!=(i if scheme=='disjoint' else 0) for i,j in enumerate(ix)]
            for i,h in enumerate(hit):
                totals[i]+=h
            totals[4]+=all(hit)
        need([Q(v,20**sample) for v in totals[:4]]==[q]*4)
        need(Q(totals[4],20**sample)=={'disjoint':Q(4,5),'common':q,'two':q*q,'iid':q**4}[scheme])
    # Verify the feasible number of occupied pairs and later units in a subset.
    feasible={(sum(a),sum(i>0 for i in a)) for a in product(range(3),repeat=12)}
    need(feasible=={(k,h) for k in range(25) for h in range((k+1)//2,min(k,12)+1)})
    need({(x+y,x) for x in range(9) for y in range(17)}
         =={(k,x) for k in range(25) for x in range(max(0,k-16),min(k,8)+1)})


def compute():
    probabilities={}
    allrows=['k\tuniform\treplacement\tpaired_low\tpaired_high\tsubset_low\tsubset_high\tunspecified_low\tunspecified_high']
    details=['k\tdesign\tnuisance_count\tmiss']
    for k in range(25):
        u=miss(24,k,4)
        r=Q(24-k,24)**4
        need(r==prod(Q(24-k,24) for _ in range(4)))
        # Check ordered draws, grouped by first three indices.
        need(r==Q(sum(24-k for _ in product(range(k,24),repeat=3)),24**4))
        d={'uniform':{0:u},'replacement':{0:r},
           'paired':{h:miss(12,h,2) for h in range((k+1)//2,min(12,k)+1)},
           'subset':{x:miss(8,x,4) for x in range(max(0,k-16),min(8,k)+1)}}
        for key,values in d.items():
            for j,v in values.items():
                details.append(row(k,key,j,v))
                need(0<=v<=1 and (k!=0 or v==1) and (k!=24 or v==0))
        probabilities[k]=d
        allrows.append(row(k,u,r,min(d['paired'].values()),max(d['paired'].values()),
                            min(d['subset'].values()),max(d['subset'].values()),int(k==0),int(k<=20)))
    limits=['design\tlimit_after_zero\tminimum_coverage\tworst_miss_at_limit\tworst_miss_above']
    for key in probabilities[0]:
        p=[max(z[key].values()) for z in probabilities.values()]
        need(p==sorted(p,reverse=True))
        L=max(k for k in range(25) if p[k]>Q(1,20))
        cov=min(1-(v if k>L else 0) for k,d in probabilities.items() for v in d[key].values())
        need(cov>=Q(19,20) and 1-p[L]<Q(19,20))
        limits.append(row(key,L,cov,p[L],p[L+1]))
    return {'population.tsv':allrows,'allocation.tsv':details,'limits.tsv':limits}


if __name__=='__main__':
    run(compute,tests)
