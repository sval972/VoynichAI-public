"""Independent replay of E2413 sheet arithmetic. No source or answer access."""
import math
from random import Random
from statistics import fmean
from collections import Counter

def interval(n,k):
    z=1.959963984540054
    den=n+z*z
    d=z*math.sqrt(k*(1-k/n)+z*z/4)
    return [max(0,(k+z*z/2-d)/den),min(1,(k+z*z/2+d)/den)]

def audit(r,n,sheets):
    def same(a,b):
        assert abs(a-b)<1.e-9
    assert len(r['fits'])==5 and len(r['components'])==15
    for rec in r['fits'].values():
        assert rec['tuning']>0 and list(map(len,rec['weights']))==[13,14,14]
        for w in rec['weights']:
            same(sum(w),1)
            assert min(w)>0
        total,move,change=rec['key_counts']
        assert total>=move>=change>=0
    b=r['bins']
    assert sum(v['n'] for v in b['all'].values())==n and len(b['all'])==sheets
    for h,v in b['all'].items():
        assert v['n']>0
        for left,right in [('train','validation'),('first','seen'),('distant','related')]:
            for k in v:
                same(v[k],sum(b.get(t,{}).get(h,{}).get(k,0) for t in (left,right)))
        assert b.get('first',{}).get(h,{}).get('n',0)>=b.get('distant',{}).get(h,{}).get('n',0)
    for tag,rows in b.items():
        coeff=r['summary'][tag]
        assert coeff['sheets']==len(rows) and coeff['n']==sum(a['n'] for a in rows.values())
        for label in ('base','added','disrupted'):
            same(coeff[label],sum(a[label]/a['n'] for a in rows.values())/len(rows))
        same(coeff['gain'],coeff['added']-coeff['base'])
        same(coeff['net'],coeff['added']-coeff['disrupted'])
        for v in rows.values():
            same(v['gain']/v['n'],(v['added']-v['base'])/v['n'])
            same(v['net']/v['n'],(v['added']-v['disrupted'])/v['n'])
    means={h:(v['added']-v['base'])/v['n'] for h,v in sorted(b['all'].items())}
    for h in means:
        same(r['drop'][h],(sum(means.values())-means[h])/(len(means)-1))
    rng=Random('sheet-resampling-v1')
    seq=list(means.values())
    a=sorted(sum(seq[int(rng.random()*len(seq))] for _ in seq)/len(seq) for _ in range(4000))
    for v,t in zip(r['interval'],[a[100],a[3899]],strict=True):
        same(v,t)
    totals=r['exposure']
    assert totals['references']>=totals['known']>=totals['movable']>=totals['changed']>=totals['changed_pool']
    assert n>=totals['event_supported']>=0 and n>=totals['event_changed_pool']>=0
    j=r['summary'].get('distant')
    ok=(fmean(seq)>=.01 and all(fmean(x for x in seq[:i]+seq[i+1:])>0 for i in range(len(seq)))
        and r['summary']['all']['net']>0 and bool(j) and j['gain']>0)
    assert ok==r['screen']
