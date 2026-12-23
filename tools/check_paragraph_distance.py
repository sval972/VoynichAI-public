"""Inventions for scope and join determination, no real rows."""
from pathlib import Path
import sys,sqlite3
from itertools import product
from dataclasses import replace
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paragraph_distance as p
import check_sheet_pair_input as s

def records(breaks,word='ab.de.fg.hi',extra=False):
    db=sqlite3.connect(':memory:')
    db.execute(s.s.DDL)
    for i in range(5):
        start=i==0 or i-1 in breaks
        end=i==4 or i in breaks
        text='<%>'*start+word+'<$>'*end
        r=s.made(text=text,num=str(i+1))
        s.insert(db,r,paragraph_start=start,paragraph_end=end,raw_text=text,
                 source_line_start=i*2+1,source_line_end=i*2+1,effective_variables={})
        if extra and i==1:
            db.execute("INSERT INTO loci VALUES('IT','f2r.88','','f2r','f2','train','EvaT','L0',1,'sentinel')")
    rows=p.src.numbered(db,s.G,s.P)
    db.close()
    return rows

def check():
    s.test()
    for flags in product((False,True),repeat=4):
        cuts=[i for i,v in enumerate(flags) if v]
        t,_=p.project(records(cuts))
        wins,_,_,_=p.scan(t)
        assert len(wins)==int(len(cuts)==1)
        if wins:
            assert p.orient(t)[0]==('earlier' if cuts[0]>=2 else 'later')
    bank=records([1])
    t,_=p.project(bank)
    assert len(p.scan(t)[0])==1 and t[0].ids==(1,2)
    assert p.project(records([1],'aa.bb.aa.dd'))[0]==t
    assert p.reason(p.project(records([1],extra=True))[0])=='gap'
    for k,v in [('opening',False),('ok',False),('loc','@'),('number',40),('serial',99),('page','p'),('zone',('P1',)),('ids',(2,))]:
        assert p.reason(t[:2]+[replace(t[2],**{k:v})]+t[3:])!='kept'
    assert p.reason([replace(x,ids=()) if j%2 else x for j,x in enumerate(t)])=='kept'
    for raw in ('ab.<%>de.fg.hi','<%><%>ab.de.fg.hi'):
        r,h,l=bank[2]
        bad=r|dict(raw_text=raw,inline_annotations=['%']*raw.count('<%>'))
        assert not p.project([(bad,h,l)])[0][0].ok
    assert p.project(records([1],'a.bb.cc,dd.ee.ff'))[0][0].ids==(1,4)
    print('16 cut patterns, continuity, placement, zone, intact indices, invariance and sentinels passed')

if __name__=='__main__':
    assert __debug__
    check()
