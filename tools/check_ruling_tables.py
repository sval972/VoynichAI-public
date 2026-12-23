"""Verify only the generated numerical exhibits against the frozen fixture design."""
import csv
from fractions import Fraction as F
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]/'reports/ruling'


def verify():
    books=list(csv.DictReader((BASE/'books.csv').read_text().splitlines()))
    tables=list(csv.DictReader((BASE/'checks.csv').read_text().splitlines()))
    assert len(books)==46==len(set(b['book'] for b in books))
    assert len(tables)==1362==len({tuple(list(r.values())[:6]) for r in tables})
    for r in tables:
        group=[b for b in books if b['book'][0]==r['case']]
        scen=r['scenario']
        if scen=='preserved':
            group=[b for b in group if b['damaged']=='0']
        elif scen=='two_extra_reports':
            group+=group[:1]*2
        elif scen!='full':
            assert scen[5:] in {b['book'] for b in group}
            group=[b for b in group if b['book']!=scen[5:]]
        pos=[]
        neg=[]
        for b in group:
            if r['case']=='E':
                assert r['target']=='earlier_fixed'
                y=int(b['book'][1:])<=8
                p={'regular':b['regular'],'surface':b['trace'],
                   'corroboration':{ '++':'+','+?':'?','?+':'?','??':'?' }.get(b['edge']+b['trace'],'-')}[r['rule']]
            else:
                i=b['book'][1]
                y=i in {'fixed':'148','prepared':'1248','aligned':'124'}[r['target']]
                assert int(b[r['target']])==y
                p='-' if F(b[r['rule']])>F(r['tolerance']) else '+'
            (pos if y else neg).extend(p*(int(b['rows']) if r['weight']=='row' else 1))
        for group,err,tag,label in [(pos,'-','miss','P'),(neg,'+','false','N')]:
            assert len(group)==int(r[label])
            assert group.count('?')==int(r['unknown_'+label])
            assert group.count(err)==int(r['F'+('N' if label=='P' else 'P')])
            called=len(group)-group.count('?')
            assert int(r['called_'+label])==called
            assert int(r['T'+label])==called-group.count(err)
            assert F(r[tag+'_lo'])==F(group.count(err),len(group))
            assert F(r[tag+'_hi'])==F(group.count(err)+group.count('?'),len(group))
            assert F(r[tag+'_called'])==F(group.count(err),called)
        n=len(pos)+len(neg)
        unknown=(pos+neg).count('?')
        wrong=pos.count('-')+neg.count('+')
        assert F(r['coverage'])==1-F(unknown,n)
        assert F(r['error_lo'])==F(wrong,n) and F(r['error_hi'])==F(wrong+unknown,n)
    print('independent reconstruction of all 1362 constructed tables passed')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('checks required')
    verify()
