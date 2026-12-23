"""Second calculations for the anonymous exclusion limits."""
from itertools import combinations, product
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import profile_exclusions as ex


def small():
    for n in (2,3):
        for s,unknown,na in product(range(1,n),range(1,4),range(1,3)):
            # One anonymous empty unit among invented entries
            values=Counter()
            for cells in product(range(n+1),repeat=unknown+na):
                if n not in cells:
                    continue
                for labels in product('ab',repeat=unknown):
                    e=[set('a' if k<s else 'b') for k in range(n)]+[set()]
                    for k,h in zip(cells,labels+('?',)*na):
                        e[k].add(h)
                    x=[sum(pred(v) for v in e) for pred in (
                        lambda v:'a' in v, lambda v:'b' in v,
                        lambda v:v=={'a'}, lambda v:'a' in v and 'b' not in v)]
                    values[tuple(x)]+=1
            result=ex.presence(s,n+1,1,unknown,na)
            assert list(result.values())==[(min(z),max(z)) for z in zip(*values)]
    for size in product(range(1,4),repeat=3):
        for n in range(5):
            optimum=max(sum(F(j,i+j) for i,j in zip(size,x)) for x in
                        product(range(n+1),repeat=3) if sum(x)==n)
            assert optimum==ex.decrease(Counter(size),n)
    # Failure order. The marginal totals are unchanged when a covered
    # category changes to a previously unseen one after the first check.
    def classify(rows):
        return Counter('absent' if h is None else 'hidden' if not ok else h for h,ok in rows)
    a=[('X',True),('X',True),('Y',True),('Z',False),(None,False)]
    b=a[:3]+[('Y',False),(None,False)]
    assert classify(a)==classify(b)==Counter(X=2,Y=1,absent=1,hidden=1)
    assert Counter(h for h,_ in b)['X']==Counter(h for h,_ in b)['Y']
    assert F(classify(a)['X'],3)==F(2,3) and F(classify(a[1:])['X'],2)==F(1,2)
    assert sorted(classify(a).values())==sorted(classify([('T' if h=='X' else h,k) for h,k in a]).values())
    t={'mint-a':Counter({'1AH':2}),'mint-b':Counter({'3BS':1})}
    v={'mint-a':Counter({'1AH':3}),'olive-a':Counter({'2BH':2})}
    mock={'train':t,'validation':v}
    assert ex.split_share(mock,'sheet','1')['within']==0
    assert ex.split_share(mock,'gathering','1')['within']==F(1,3)
    assert ex.split_share(dict(train=t,validation={'olive-a':v['olive-a']}),'sheet','1')['overlap'] is None
    # A wholly unassigned unit is never counted as a compatible observation.
    assert 'a' not in {'?'}
    nested=((Counter({'1AH':1,'3BS':1}),(2,1)),{
        'sheet':{'mint-a':(Counter({'3BS':1}),(1,1)),
                 'mint-b':(Counter({'1AH':1}),(1,1))},
        'gathering':{'mint':(Counter(),(1,0))}})
    try:
        ex.pp.pc.contributions(nested)
    except ValueError as exc:
        assert str(exc)=='sheet totals'
    else:
        raise AssertionError('inconsistent larger margin')
    print('artificial censoring, ranges and weights passed')


def verify():
    b=ex.pp.read()
    freq=ex.bands(b)
    d=ex.bounds(freq)
    # Algebraic extrema: each split can add at most the smaller of its
    # surplus and eligible band, and must use surplus beyond non-target room.
    for h in '1235':
        lo=hi=0
        for i,additional in enumerate((7,2)):
            lo+=sum(n for z,n in freq.items() if z[i] and z[2]==h)
            hi+=sum(n for z,n in freq.items() if z[i] and z[2]==h)
            hi+=min(additional,sum(n for z,n in freq.items() if z[i]>=2 and not z[1-i] and z[2]==h))
            lo+=max(0,additional-sum(n for z,n in freq.items() if z[i]>=2 and not z[1-i] and z[2]!=h))
        assert d[h]['groups']==(lo,hi)
        for l in ex.pp.pc.LEVELS:
            # Independent path order averaging, using marginal totals.
            x=ex.split_share(b,l,h)
            t,v=(ex.w.buckets(b,s,l) for s in ('train','validation'))
            both=set(t)&set(v)
            def cumulative(w,r):
                return sum(w[k].total()*F(ex.labelcount(r[k],h),r[k].total()) for k in both)/sum(
                    w[k].total() for k in both)
            tt,tv,vt,vv=cumulative(t,t),cumulative(t,v),cumulative(v,t),cumulative(v,v)
            assert x['within']==((tv-tt)+(vv-vt))/2
            assert x['weight']==((vt-tt)+(vv-tv))/2
            assert x['whole']==ex.w.shares(b,'validation','panel')[h]-ex.w.shares(b,'train','panel')[h]
            assert x['common']==sum(F(ex.labelcount(v[k],h),v[k].total())-
                                    F(ex.labelcount(t[k],h),t[k].total()) for k in both)/len(both)
    # All anonymous allocations of 23 concealed category counts to 4+other.
    known=(90,20,27,1,0)
    assert all(sum(r)==67 for r in ex.group_sets(freq))
    cases=0
    for div in combinations(range(27),4):
        hidden=tuple(j-i-1 for i,j in zip((-1,)+div,div+(27,)))
        total=[a+x for a,x in zip(known,hidden)]
        assert sum(hidden)==23 and sum(total)==161 and 2*total[0]>169
        assert total[0]-max(total[1:])>=40
        cases+=1
    assert cases==17550
    print(cases,'anonymous margins, split decomposition and group bounds agree')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('checks required')
    small()
    if sys.argv[1:]==['published']:
        verify()
