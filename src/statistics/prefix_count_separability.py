"""Fixed second-word-length / full word-count separability, conditional on page."""
import math
from fractions import Fraction
import numpy as np

VIEWS=('ZL_EVA','IT_EVA')

def project(packet,split,fit_groups,view):
    rows=packet['rows'];expected={'ZL_EVA':(682,43),'IT_EVA':(1575,45)}[view]
    assert len(rows)==expected[0] and len({r['group'] for r in rows})==expected[1]
    assert len({r['source_index'] for r in rows})==len(rows)
    assert len({r['locus'] for r in rows})==len(rows)
    for r in rows:
        assert r['analysis_role']=='train' and r['actual_glyphs_or_firstword_supplied'] is False
        assert type(r['source_index']) is int and r['source_index']>=0
        assert type(r['K']) is int and 3<=r['K']<=64
        assert type(r['fold']) is int and 0<=r['fold']<5
        assert r['group'] not in fit_groups[view][str(r['fold'])]
        assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages']
        assert len(r['lengths'])==r['observed_words']==r['K']-1
        assert all(type(n) is int and n>0 for n in r['lengths']) and sum(r['lengths'])<=4096
        assert r['source_path'].startswith(f'results/E1150/v1/{view}/')
        assert len(r['source_sha256'])==64 and all(c in '0123456789abcdef' for c in r['source_sha256'])
    return [dict(r,L2=r['lengths'][0]) for r in rows]

def pages(rows):
    grouped={}
    for r in rows:grouped.setdefault(r['page'],[]).append(r)
    result=[]
    for page,rs in sorted(grouped.items()):
        rs=sorted(rs,key=lambda r:r['source_index'])
        assert len({(r['group'],r['fold']) for r in rs})==1
        result.append(dict(page=page,group=rs[0]['group'],fold=rs[0]['fold'],
            source_indices=[r['source_index'] for r in rs],K=[r['K'] for r in rs],L=[r['L2'] for r in rs]))
    return result

def readiness(ps):
    mutable=[p for p in ps if len(set(p['K']))>1 and len(set(p['L']))>1]
    n=sum(len(p['K']) for p in mutable);g=len({p['group'] for p in mutable})
    return dict(lines=sum(len(p['K']) for p in ps),pages=len(ps),groups=len({p['group'] for p in ps}),
                mutable_lines=n,mutable_pages=len(mutable),mutable_groups=g,ready=n>=100 and g>=10)

def independent_covariance(k,l):
    """Independent centered numerator; no producer dot-minus-means code."""
    n=len(k);a=sum(k);b=sum(l)
    return Fraction(sum((n*x-a)*(n*y-b) for x,y in zip(k,l)),n*n)

def properties(ps,audit=False):
    D=math.lcm(*(len(p['K']) for p in ps));C=0;VK=0;VL=0;lo=0;hi=0;var=Fraction(0)
    for p in ps:
        k,l=p['K'],p['L'];n=len(k)
        if audit:
            cov=independent_covariance(k,l);v=independent_covariance(k,k);w=independent_covariance(l,l)
            lower=independent_covariance(sorted(k),sorted(l,reverse=True));upper=independent_covariance(sorted(k),sorted(l))
            vals=[x*D for x in (cov,v,w,lower,upper)];assert all(x.denominator==1 for x in vals)
            c,vk,vl,mn,mx=map(int,vals)
        else:
            a,b=sum(k),sum(l);unit=D//n
            c=D*sum(x*y for x,y in zip(k,l))-unit*a*b
            vk=D*sum(x*x for x in k)-unit*a*a;vl=D*sum(y*y for y in l)-unit*b*b
            mn=D*sum(x*y for x,y in zip(sorted(k),sorted(l,reverse=True)))-unit*a*b
            mx=D*sum(x*y for x,y in zip(sorted(k),sorted(l)))-unit*a*b
        assert vk>=0 and vl>=0 and mn<=c<=mx
        C+=c;VK+=vk;VL+=vl;lo+=mn;hi+=mx
        if n>1:var+=Fraction(vk*vl,n-1)
    assert VK>0 and VL>0
    denom=math.sqrt(VK*VL)
    return dict(scale=D,C=C,VK=VK,VL=VL,r=C/denom,slope=C/VK,
        attainable_r=[lo/denom,hi/denom],attainable_C=[lo,hi],
        reference_mean_C=0,reference_variance_C=dict(numerator=var.numerator,denominator=var.denominator))

def permutation_score(ps,donors,D,audit=False):
    assert len(ps)==len(donors);total=Fraction(0) if audit else 0
    for p,ix in zip(ps,donors):
        k,l=p['K'],p['L'];n=len(k);assert sorted(ix)==list(range(n));permuted=[l[i] for i in ix]
        if audit:total+=independent_covariance(k,permuted)
        else:total+=D*sum(x*y for x,y in zip(k,permuted))-(D//n)*sum(k)*sum(l)
    if audit:
        total*=D;assert total.denominator==1;return int(total)
    return total

def rank(observed,draws):return (1+sum(abs(x)>=abs(observed) for x in draws))/(len(draws)+1)

def reference(ps,seed,audit=False,budget=lambda:None):
    prop=properties(ps,audit);rng=np.random.Generator(np.random.PCG64(seed));indices=[];scores=[]
    for d in range(1999):
        ix=[rng.permutation(len(p['K'])).tolist() for p in ps]
        indices.append(ix);scores.append(permutation_score(ps,ix,prop['scale'],audit))
        if d%25==0:budget()
    return dict(properties=prop,donor_indices=indices,scores=scores,p_two_sided=rank(prop['C'],scores),
        sample_mean_C=sum(scores)/len(scores),sample_second_moment_C=sum(x*x for x in scores)/len(scores))

def decision(configurations):
    assert len(configurations)==2
    if all(c['r']<=-.10 and c['p_two_sided']<=.05 for c in configurations):return 'NEGATIVE_PREFIX_COUNT_ASSOCIATION'
    if all(c['r']>=.10 and c['p_two_sided']<=.05 for c in configurations):return 'POSITIVE_PREFIX_COUNT_ASSOCIATION'
    return 'NO_ROBUST_PREFIX_COUNT_DEPARTURE'
