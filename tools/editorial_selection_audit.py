"""E2447 denominator audit. Only the published aggregate and invented counts."""
from collections import Counter
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PANELS = ('union', 'admit', 'both', 'single_pair')
UNITS = ('split', 'gathering', 'sheet')
DOUBT = 'definite/spacing'


def flat(v):
    c = Counter()
    for p in PANELS:
        z = v[p]
        c[p] = z['n']
        for t in ('presence', 'multiplicity', 'quality'):
            assert sum(z[t].values()) == z['n']
            for k, n in z[t].items():
                c[p, t, k] = n
        assert not z['presence'].keys() - {'IT', 'ZL', 'both'}
        x, y, b = counts(z)
        m = Counter(z['multiplicity'])
        assert (x, y, b) == (m['1/0'], m['0/1'], m['1/1']+m['1/2']+m['2/1']+m['2/2'])
    for t in ('first', 'issues'):
        for k, n in v[t].items():
            c[t, k] = n
    assert all(n >= 0 for n in c.values())
    assert c['admit'] == c['first', 'admit'] and sum(v['first'].values()) == c['union']
    assert c['both'] == counts(v['admit'])[2]
    assert c['single_pair'] == c['admit', 'multiplicity', '1/1']
    i, f = map(Counter, (v['issues'], v['first']))
    assert not i.keys() - {'IT_letter','IT_integrity','ZL_letter','ZL_integrity','ZL_annotation','unequal'}
    assert i['unequal'] == f['unequal']
    assert sum(n for k,n in i.items() if k.startswith('ZL_')) + i['unequal'] + c['admit'] == c['union']
    assert i['IT_letter'] == f['IT_letter'] and i['IT_integrity'] == f['IT_integrity']
    assert i['ZL_annotation'] == f['ZL_annotation']
    return +c


def counts(z):
    p = Counter(z['presence'])
    return p['IT'], p['ZL'], p['both']


def overlap(n, a, b):
    return max(0, a+b-n), min(a, b)


def verify(d):
    full = flat(d['full'])
    for t in (*UNITS, 'presence', 'quality', 'count'):
        assert sum((flat(v) for v in d[t].values()), Counter()) == full
        if t in UNITS:
            assert d[t].keys() == d['omit_'+t].keys()
            for k,v in d[t].items():
                assert flat(v)+flat(d['omit_'+t][k]) == full
    for t in ('gathering','sheet'):
        for p in PANELS:
            assert sum(bool(v[p]['n']) for v in d[t].values()) == d['full'][p][t+'s']
            for k,v in d[t].items():
                assert bool(v[p]['n']) + d['omit_'+t][k][p][t+'s'] == d['full'][p][t+'s']
    for edition,key in [('IT','1/0'),('ZL','0/1')]:
        assert d['presence'][edition] == d['count'][key]
    assert [counts(d['full'][p]) for p in PANELS] == [(11,12,365),(0,8,171),(0,0,171),(0,0,143)]
    bounds = []
    for v in d['sheet'].values():
        i = Counter(v['issues'])
        bounds.append(overlap(i['IT_integrity']+i['IT_letter'],i['IT_integrity'],i['ZL_integrity']))
    assert tuple(map(sum,zip(*bounds))) == (13,14)
    # Independently recover the assessed denominator and retained total from ZL flags.
    for key,reference in [('IT',(1,0)),('ZL',(9,8)),('both',(235,171))]:
        z=d['presence'][key]
        usable=z['union']['n']-sum(n for k,n in z['issues'].items() if k.startswith('ZL_'))
        assert (usable,usable-z['issues']['unequal'])==reference
    # Gathering quality contrasts using only each side's margins and the direction total.
    for direction in ('IT','ZL'):
        cap = d['quality'][DOUBT]['union']['presence'][direction]
        intervals = {}
        for k,v in d['gathering'].items():
            z = v['union']
            a = z['presence'].get(direction,0)
            if a:
                intervals[k] = overlap(z['n'],a,z['quality'].get(DOUBT,0))
        solutions = [w for w in product(*(range(a,b+1) for a,b in intervals.values())) if sum(w)==cap]
        print(direction, intervals, solutions)
        assert len(solutions) == 1
    print('admitted doubtful ZL only', {k:v['admit']['quality'].get(DOUBT,0)-v['both']['quality'].get(DOUBT,0)
           for k,v in d['gathering'].items() if counts(v['admit'])[1]})


def div(a,b):
    return F(a,b) if b else 'NA'


def table(d):
    yield ['panel','scope','unit','n','ITonly','ZLonly','both','ITonly/ZLonly','discordance_rate',
           'share_of_panel_discordances','signed_rate','ZLdoubt','ZLdoubt_in_both_if_admitted']
    for p in ('union','admit'):
        x,y,_ = counts(d['full'][p])
        for t in ('full', *UNITS, *('omit_'+u for u in UNITS)):
            units = d[t] if t!='full' else {'all':d[t]}
            rates, signed, signs, zeros = [], [], Counter(), []
            for k,v in units.items():
                z = v[p]
                a,b,c = counts(z)
                n = z['n']
                yield [p,t,k,n,a,b,c,div(a,b),div(a+b,n),div(a+b,x+y),div(a-b,n),
                       z['quality'].get(DOUBT,0), v['both']['quality'].get(DOUBT,0) if p=='admit' else 'NA']
                if n:
                    rates.append(F(a+b,n))
                    signed.append(F(a-b,n))
                    signs[(a>b)-(a<b)] += 1
                else:
                    zeros.append(k)
            print(p,t,len(rates),dict(signs),'mean %',*[round(float(sum(u)/len(u)*100),4) for u in (rates,signed)],'empty',zeros)


def tests():
    for n in range(7):
        for a,b in product(range(n+1),repeat=2):
            possible = {sum(j<a for j in pick) for pick in combinations(range(n),b)}
            l,h = overlap(n,a,b)
            assert possible == set(range(l,h+1))
    # Four invented fields. Integers are counts, not positions.
    final = (1,1,1,0), (1,1,0,1)
    copy = lambda pair: (pair[0],pair[0])
    # Independent initial decisions and identity review, versus a shared review.
    independent = ((1,1,1,0),)*2
    assert copy(final)==independent==copy(copy(final)) and final!=independent
    rich = (1,1,1,1)
    histories = [(rich,final[1]),(final[0],rich)]
    for i,h in enumerate(histories):
        # Editorial review leaves both untouched. Converter suppresses a symbol class.
        assert sum(h[i])>sum(h[1-i])
        assert tuple(tuple(x*y for x,y in zip(a,b)) for a,b in zip(h, final))==final
    assert [tuple(sum(x)-sum(y) for x,y in zip(h,final)) for h in histories]==[(1,0),(0,1)]
    # A list of changed units alone gives no direction when additions are allowed.
    assert sum((1,0))==sum((0,1)) and sum((1,0))<sum((1,1)) and sum((0,1))>sum((0,0))
    certain, doubtful = (1,0,0,1),(0,1,1,0)
    assert tuple(map(max,certain,doubtful))==rich
    assert tuple(0 if x==2 else x for x in (2,1,2,1))==(0,1,0,1)
    # The tuple includes multiplicity, eligibility, and a catalogued unit.
    def summary(rows):
        assert len({r[0] for r in rows})==len(rows)
        return sum(bool(a)-bool(b) for _,a,b,ok,u in rows if ok), sum(a==b==1 for _,a,b,ok,u in rows if ok)
    rows = [(1,1,0,False,1),(2,0,1,True,2),(3,1,1,True,3),(4,1,2,True,3)]
    assert summary(rows)==(-1,1) and summary(rows[2:])==(0,1)
    assert summary([(i,b,a,v,u) for i,a,b,v,u in rows])==(1,1)
    assert summary([(i,a,b,True,u) for i,a,b,v,u in rows])==(0,1)
    try:
        summary(rows+rows[:1])
    except AssertionError:
        pass
    else:
        raise AssertionError('duplicate accepted')
    flags = [('I','Z'),('I',),('Z',),()]
    first = lambda L: Counter(r[0] if r else 'ok' for r in L)
    assert first(flags)==Counter(I=2,Z=1,ok=1) and first([r[::-1] for r in flags])==Counter(I=1,Z=2,ok=1)
    assert div(0,0)=='NA' and div(0,1)==0


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('checks required')
    tests()
    raw = (ROOT/'reports/letter_site/O.json').read_bytes()
    if sha256(raw).hexdigest() != '19f660e0e7aef3960db5ae2dcc6ea19efc72363fb05a2b77d11a20bfaf0de57a':
        raise SystemExit('aggregate changed')
    data = json.loads(raw)['counts']
    verify(data)
    import io
    out = io.StringIO()
    csv.writer(out,lineterminator='\n').writerows(table(data))
    path = ROOT/'reports/editorial_audit/selection.csv'
    if sys.argv[1:]==['--save']:
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(out.getvalue().encode())
    else:
        assert path.read_text()==out.getvalue()
    print('selection checks passed')
