"""E2412 model tests. Generated pages only, no corpus or answer key."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from itertools import product
from dataclasses import replace
from collections import Counter,defaultdict
from math import exp2,isclose,isfinite,fsum
from sheet_pair_coverage import Line
import sheet_pair_model as m


def fixture(n=5):
    for f in range(n):
        for l in range(4):
            page='test'+str(f)
            yield Line('mock',page,page,'train',page,f,'h','s','a',l,page+'.'+str(l),
                       'P0','strict',('aaa','a','aba','b','aaa','a','aba','b') if l%2 else
                       ('aba','b','aaa','a','aba','b','aaa','a'))


def edits(x):
    return ({x[:i]+x[i+1:] for i in range(len(x))} |
            {x[:i]+z+x[i+1:] for i in range(len(x)) for z in 'ab'} |
            {x[:i]+z+x[i:] for i in range(len(x)+1) for z in 'ab'})-{'',x}


def check():
    if not __debug__:
        raise RuntimeError
    words=[''.join(t) for n in range(1,7) for t in product('ab',repeat=n)]
    for x in words[:62]:
        assert {y for y in words if m.one(x,y)}==edits(x)
        assert m.degree(x,2)==len(edits(x))
    rows=list(fixture())
    law=m.Law(rows,'strict','ab')
    c,y,r=next(m.stream(rows,'strict'))
    assert c.before is None and len(c.seen)==1 and y not in c.seen
    # Exhaust the finite support of empirical, repeat and edit terms. Account
    # independently for all longer strings via Markov survival at length six.
    mass={'^':1.0}
    for _ in range(6):
        new=Counter()
        for a,p in mass.items():
            cnt=law.letters[a]
            for b in 'ab':
                new[b]+=p*(1+cnt[b])/(cnt.total()+2+(a!='^'))
        mass=new
    tail=sum(mass[a]*sum(1+law.letters[a][b] for b in 'ab')/(law.letters[a].total()+3) for a in mass)
    # Every infinite tail component is proportional to the spelling mass.
    for ctx,_,_ in list(m.stream(rows[:1],'strict')):
        ps=[list(map(exp2,law.parts(ctx,w))) for w in words]
        ratios=[0 if p==m.NEG else exp2(p-law.spell('a'*7)) for p in law.parts(ctx,'a'*7)]
        assert len(ratios)==14
        for d,col in zip(ratios,zip(*ps),strict=True):
            assert isclose(fsum(col)+d*tail,1,abs_tol=1e-11,rel_tol=0)
    z=replace(rows[0],rule='uncertain',slots=('a','b',None,'a','b','a'))
    assert not list(m.stream([z],'strict'))
    triples=list(m.stream([z],'local'))
    assert [p.slot for p,_,_ in triples]==[0,3,4]
    assert triples[1][0].before is None and triples[1][0].seen==Counter('aba')
    assert triples[2][0].before=='a' and triples[2][0].recent==('a','b')
    # Changing answer and future line length cannot change a present distribution.
    fit=m.fit(rows[4:],'strict','ab')
    assert fit[0].shifts[1]>0 and fit[0].shifts[2]>0
    for w in fit[1].values():
        assert isclose(sum(w),1) and min(w)>0
    def first(page):
        ctx,_,_=next(m.stream(page,'strict'))
        return [m.predict(fit,ctx,w) for w in words[:10]]
    assert first(rows[:4])==first([replace(rows[0],slots=(c.last,'bab','a','a'))])
    assert all(isfinite(v) and v<0 for v in m.predict(fit,c,'b'*1600).values())
    assert m.predict(fit,c,y)['added']>m.predict(fit,c,y)['base']
    exact=list(m.forecast(rows,'strict','ab'))
    assert len(exact)==140
    for (f,ctx,target,r,ps) in exact:
        assert r.sheet not in f[0].sheets and r.page not in f[0].pages
        assert all(isfinite(t) and t<0 for t in ps.values())
    def bad(args):
        try:
            list(m.forecast(args,'strict','ab'))
        except ValueError:
            return
        raise AssertionError
    bad(rows+[replace(rows[0],order=4,fold=1)])
    bad(rows+[replace(rows[0],order=4,w='else')])
    # All legal content changes at an event's answer slot affect the next
    # predictor but never its own predictor pool or shuffle seed.
    seq=[((1,2,4),x,i%2) for i,x in enumerate(('aaa','aba','abb','aab')*30)]
    shuffled,stats=m.rearrange(seq)
    def counts(alt):
        return Counter((p,m.edge(a),parity,b) for (p,a,parity),b in zip(seq,alt,strict=True))
    assert counts(shuffled)==counts([t[1] for t in seq])
    for i in range(len(seq)-1):
        ch=seq.copy()
        ch[i+1]=(ch[i+1][0],'b',ch[i+1][2])
        assert m.rearrange(ch)[0][i]==shuffled[i]
    # Reversal of input iteration order, without changing line order, is irrelevant.
    assert m.fit(rows[4:][::-1],'strict','ab')[1]==fit[1]
    from sheet_pair_summary import report,summarize
    out=report(rows,'strict',{rows[0].key():{0}},'ab',200)
    assert out['support']['common']['n']==1
    primary=out['support']['all']
    assert primary['counts']['immediate']==primary['counts']['interrupted']==0
    assert primary['counts']['eligible_interrupted']==120
    assert primary['gain']>0 and primary['net']>0
    assert isclose(primary['gain'],sum(ps['added']-ps['base'] for *_,ps in exact)/len(exact))
    unequal=summarize({'a':Counter(n=2,gain=4),'b':Counter(n=8,gain=-8)},200)
    assert unequal['gain']==.5 and unequal['drop_one']==(-1,2)
    assert unequal['fixed_fit_range']==[-1,2]
    rep=report([replace(r,slots=('a','b','a','a')) for r in rows],'strict',None,'ab',0)
    counts=rep['support']['all']['counts']
    external=[replace(r,slots=('w','þ','w')) for r in rows]
    bad(external)
    assert report(external,'strict',None,'wþ',0)['support']['all']['n']==40
    assert counts['immediate']==counts['interrupted']==20
    assert 0<counts['added_interrupted']<40
    print('62 exact neighborhoods, 14 normalized components, causal prediction, gaps, split and 119 overlap tests passed')


if __name__=='__main__':
    check()
