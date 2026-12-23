"""Invention-only direct checks. No reading of external records."""
from fractions import Fraction as F
from itertools import product,combinations
from collections import Counter
from math import prod
from pathlib import Path
import sys
import json
sys.path.insert(0,str(Path(__file__).absolute().parent))
import fixtures
import pair
from pair import producer,auditor


def refuse(fn,*args):
    try:
        fn(*args)
    except (TypeError,KeyError,IndexError,ValueError,AssertionError,OSError):
        return
    raise AssertionError('missing refusal')


def direct(groups):
    # Enumerate actual labeled choices. Explicit menu sum over pre-total products.
    vals = [[sum(i<y for i in a) for a in combinations(range(n),q)] for n,y,q in groups]
    full = Counter(product(*vals))
    mass = []
    for menu in [(1,),(1,16),(2,8)]:
        raw = Counter()
        for rates in product(menu,repeat=len(groups)):
            den = prod(sum(r**v for v in choices) for r,choices in zip(rates,vals))
            for xs,count in full.items():
                raw[xs] += F(count*prod(r**x for r,x in zip(rates,xs)),den)
        mass.append(raw)
    tested = 0
    for total in sorted(set(map(sum,full))):
        keep = [v for v in full if sum(v)==total]
        means = [F(sum(x[i]*full[x] for x in keep),sum(full[x] for x in keep)) for i in range(len(vals))]
        var = [sum((x[i]-m)**2*full[x] for x in keep)/sum(full[x] for x in keep)
               for i,m in enumerate(means)]
        scores = {x:sum(min(16,(v-m)**2//s) for v,m,s in zip(x,means,var) if s) for x in keep}
        laws = []
        for raw in mass:
            law = Counter()
            for x in keep:
                law[scores[x]] += raw[x]/sum(raw[u] for u in keep)
            laws.append(law)
        for x in keep:
            panels = tuple((min(v)+i,tuple((i+2)*v.count(k) for k in range(min(v),max(v)+1)),x[i]+i)
                           for i,v in enumerate(vals))
            K = sum(p[-1] for p in panels)
            a,b = producer.produce(panels,K),auditor.audit(panels,K)
            assert a==b and a[1]==tuple(laws) and a[2]==scores[x]
            assert a[3]==tuple(sum(p for j,p in law.items() if op(j,a[2]))
                               for law,op in zip(laws,(int.__ge__,int.__le__)))
            pair.compare(a,b,pair.controls(laws))
            tested += 1
    return tested


def checks():
    assert __debug__
    a,b,c,d,e = (2,1,1),(4,2,2),(3,3,1),(3,2,2),(4,0,3)
    num = sum(direct(case) for case in [(a,b,c),(c,e),(a,a,b,d),(b,b,b),(a,b,d,e),(a,)*5])
    big = 10**350+1
    skew = ((11,(big,1),12),(5,(1,big),5),(4,(1,),4))
    p = producer.produce(skew,21)
    assert p==auditor.audit(skew,21) and p[2]==32
    for i in range(5):
        bad = list(p)
        bad[i] = None
        refuse(pair.compare,p,tuple(bad),pair.controls(p[1]))
    # Exact equality at .05 rejects, a slightly larger tail rounding to .05 does not.
    assert producer.cutoff({0:19,1:1})[0]==1
    assert auditor.tails({0:1,1:19},False)[0]==F(1,20)
    assert producer.cutoff({0:19*10**10-1,1:10**10})[0]==2
    seen = set()
    for r,s in product([F(1,20),F(1,20)+F(1,10**11)],repeat=2):
        laws = ({0:1-r,1:r/2,2:r/2},{0:s/2,1:s/2,2:1-s},{i:F(1,3) for i in range(3)})
        ref = pair.controls(laws)
        value = ((),laws,1,(r,s),(r<=F(1,20),s<=F(1,20)))
        value = (({},),*value[1:])
        result = pair.compare(value,value,ref)
        seen.add(value[-1])
        assert result['upper']==result['lower']=='0.050000000'
        rows = dict(ZL=result,IT=result)
        pair.release(pair.canonical(dict(rows,shared=pair.shared(rows))),{k:(1,ref[2]) for k in rows})
    assert len(seen)==4
    for u,v in product(seen,repeat=2):
        rows = {k:dict(reject_common=c,reject_wide=w) for k,(c,w) in zip(('ZL','IT'),(u,v))}
        assert pair.shared(rows)==dict(common=u[0] and v[0],wide=u[1] and v[1])
    # Unread values are not decoded.
    old = json.loads
    def limited(data):
        assert b'decoy' not in data
        return old(data)
    try:
        json.loads = limited
        out = fixtures.play()
    finally:
        json.loads = old
    for fault in ('tree','digest','late','duplicate'):
        refuse(fixtures.play,False,None,fault)
    for fault in range(14):
        f = fixtures.make()
        (split,obj),spec,sizes,ref = f
        cfg = obj['configurations'][2]
        by = cfg['by_group']
        g = by['train0']
        w = g['distribution']
        if fault==0: g['observed'] = True
        if fault==1: del g['observed']
        if fault==2: g['observed'] = 4
        if fault==3: by['validation0'] = by.pop('train1')
        if fault==4: split['DENY'] = split.pop('train0')
        if fault==5: del by['train2']
        if fault==6: cfg['configuration'] = 'IT_STA'
        if fault==7: w['weights'] = ['1','1','2']
        if fault==8: w['denominator'] = '04'
        if fault==9: g['observed'] = 1
        if fault==10: g['observed'],by['train1']['observed'] = 1,1
        if fault==11: ref['IT'] = fixtures.SCALE['IT']
        if fault==12: w['extra'] = 1
        if fault==13: w['offset'] = 2
        refuse(fixtures.play,False,f)
    limits = {k:(2,'gap') for k in ('IT','ZL')}
    refuse(pair.release,out[:-1],limits)
    for bad in ({'J':True},{'J':33},{'upper':'0.000000001'},{'other':True},{'reject_wide':0}):
        doc = json.loads(out)
        doc['IT'].update(bad)
        refuse(pair.release,pair.canonical(doc),limits)
    doc = json.loads(out)
    doc['shared']['wide'] = True
    refuse(pair.release,pair.canonical(doc),limits)
    print('direct allocations',num,'skew/clip, equality, four outcomes, 16 combinations, 30 refusals passed')


if __name__=='__main__':
    checks()
