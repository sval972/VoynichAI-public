"""Independent small exact distributions, assignments, holdout and EM checks on inventions."""
from pathlib import Path
from itertools import product
from collections import Counter,defaultdict
from dataclasses import replace
from fractions import Fraction as F
from random import Random
from math import isclose,exp2
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import remote_mixture as z
from remote_opportunity import checks
from check_sheet_pair_model import fixture
import sheet_pair_model as m

def far(x,y):
    v=list(range(len(y)+1))
    for i,c in enumerate(x):
        u=[i+1]
        for j,b in enumerate(y):
            u.append(min(v[j+1]+1,u[j]+1,v[j]+(c!=b)))
        v=u
    return v[-1]>1

def direct(rows,abc):
    bags=defaultdict(list)
    for r in rows:
        if r.rule=='strict':
            bags[r.page].extend(t for t in r.slots if t is not None)
    df=Counter(t for b in bags.values() for t in set(b))
    d=z.Donors(rows,abc)
    assert sorted(d.perm)==sorted(d.perm.values())==sorted(df)
    assert all((a[:1],a[-1:],len(a),df[a].bit_length())==
               (b[:1],b[-1:],len(b),df[b].bit_length()) for a,b in d.perm.items())
    assert len(d.movable)>0 and d.stats[2]>0
    for past in [('aaa',),('aaaaaa',),('a','aba','bbb'),tuple(sorted(df))]:
        pool=z.Remote(d)
        for i in range(1,len(past)+1):
            pool.advance(past[:i])
        expected=[Counter() for i in range(3)]
        for a in past:
            for channel,k in enumerate([a,a,d.perm.get(a,a)]):
                pools=[]
                for b in bags.values():
                    if any(((s[0],len(s),s[-1])==(a[0],len(a),a[-1]) if channel==0 else s==k) for s in b):
                        clean=[s for s in b if far(s,a)]
                        if clean:
                            pools.append(clean)
                if not pools:
                    expected[channel][None]+=F(1,len(past))
                for v in pools:
                    for y in v:
                        expected[channel][y]+=F(1,len(v)*len(pools)*len(past))
        assert all(sum(c.values())==1 for c in expected)
        for y in [*df,'bbbbbbbbbb']:
            p=pool.logs(y,-4)
            for k,c in enumerate(expected):
                assert isclose(exp2(p[k]),float(c[y]+c[None]/16),abs_tol=1e-13)

def main():
    checks()
    small=[''.join(p) for n in range(1,5) for p in product('ab',repeat=n)]
    assert all(far(a,b)==(a!=b and not m.one(a,b)) for a,b in product(small,repeat=2))
    abc='abc'
    rows=list(fixture())
    more=[replace(r,page=r.page+'x',loc=r.loc+'x',slots=('bbb','bb','aa','aaa','aba','bba','abc')) for r in rows]
    rows+=more
    rows[0]=replace(rows[0],slots=('aaa','baa','aa','a','a','a'))
    rows[1]=replace(rows[1],rule='short')
    rows[-1]=replace(rows[-1],slots=('a',None,'bb','ab','a'))
    train=[x for x in rows if x.fold]
    test=[x for x in rows if not x.fold]
    extra=[replace(train[0],page='minimal',slots=('aaa','aa','aba'),loc='minimal.0')]
    direct(train+extra,abc)
    direct(train,abc)
    d=z.Donors(train,abc)
    old=m.Law(train,'strict',abc)
    data=list(z.evaluate(d,test))
    assert len(data)==sum(len(x.pairs('strict')) for x in test if x.order>=2)
    for c,y,r,parts,ex in data:
        assert parts[:12]==old.parts(c,y)[:12]
        anchors=sorted({x.slots[t] for x in test if x.page==r.page and x.order<=r.order-2 for t in x.ids('strict')})
        assert len(anchors)==ex[0]
        pp=z.Remote(d)
        pp.advance(anchors)
        assert pp.logs(y,parts[1])==parts[-3:]
    fit,n=z.fit(train,abc)
    panels=[]
    for f in range(1,5):
        sub=z.Donors([x for x in train if x.fold!=f],abc)
        panels.extend(v for c,y,r,v,ex in z.evaluate(sub,[x for x in train if x.fold==f]))
    assert len(panels)==n
    for j in range(3):
        q=m.em([m.relative(z.choose(v,j)) for v in panels])
        assert max(abs(x-y) for x,y in zip(q,fit[j]))<1e-12
    # Change everything after the context including the assessment provenance label.
    c,y,r,v,ex=data[0]
    altered=[replace(x,split='validation',slots=tuple('cccccc' if x.page==r.page and
                (x.order>r.order or x.order==r.order and i>c.slot) else w for i,w in enumerate(x.slots))) for x in test]
    cc,answer,_,other,e=next(z.evaluate(d,altered))
    assert answer!=y and cc==c and ex==e
    for bank in [test,altered]:
        pp=z.Remote(d)
        pp.advance(sorted({x.slots[i] for x in bank if x.page==c.page and x.order<=r.order-2 for i in x.ids('strict')}))
        parts=d.base.parts(cc,y)[:12]
        assert z.predict(parts+pp.logs(y,parts[1]),fit)==z.predict(v,fit)
    for bad in [train[:1],[replace(test[0],page=train[0].page)],[replace(test[0],w='bad')]]:
        try:
            list(z.evaluate(d,bad))
        except ValueError:
            continue
        raise AssertionError('missed leakage')
    print('direct edit DP and rational side averages, eligibility, unknowns, movement, base, nested fits, future, labels and fold isolation passed')

if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise SystemExit(2)
    main()
