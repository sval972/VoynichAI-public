"""Inventions and source-specific AM 302 checks. Aggregate output only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import am302_positions as pos
import am302_spelling as m
import am302_audit as audit
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations,permutations,product
from math import comb
from xml.etree import ElementTree as ET
import json


def exhaustive(pages,k,wide):
    pools=defaultdict(list)
    tags={}
    for p,lines in pages.items():
        for l,line in enumerate(lines):
            for i,(x,d) in enumerate(line):
                idx=p,l,i
                pools[None if wide else p,d,len(x)].append(idx)
                tags[idx]=x
    units=list(pools.values())
    outcomes=[]
    for assignment in product(*(permutations([tags[t] for t in ids]) for ids in units)):
        plan={t:x for ids,vals in zip(units,assignment) for t,x in zip(ids,vals)}
        y=[]
        for p,lines in pages.items():
            outside=[x for (q,l,i),x in plan.items() if p!=q]
            scores={x:F(comb(len(outside)-outside.count(x),k),comb(len(outside),k)) for x in tags.values()}
            gaps=[]
            for l,line in enumerate(lines):
                ends=[scores[plan[p,l,i]] for i in range(1,len(line)-1)
                      if tuple(map(len,line[i]))==tuple(map(len,line[-1]))]
                if ends:
                    gaps.append(scores[plan[p,l,len(line)-1]]-sum(ends)/len(ends))
            if gaps:
                y.append(sum(gaps)/len(gaps))
        assert y
        outcomes.append(sum(y)/len(y))
    ex=sum(outcomes)/len(outcomes)
    return ex,sum((v-ex)**2 for v in outcomes)/len(outcomes),min(outcomes),max(outcomes)


def XML():
    def w(letter):
        return '<w><facs>'+letter+'</facs><dipl>'+letter+'</dipl></w>'
    def lb(n):
        return '<lb ed="ms" n="'+str(n)+'"/>'
    def pb(n):
        return '<pb ed="ms" n="'+str(n)+'"/>'
    def both(mark):
        return '<w><facs>a'+mark+'b</facs><dipl>a'+mark+'b</dipl></w>'
    bad='<w><facs>x</facs><dipl><unclear>x</unclear></dipl></w>'
    a=pb(1)+w('a')+lb(1)+w('a')*2+lb(2)+bad+lb(3)+w('a')+lb(4)+w('b')
    b=lb(1)+w('a')*2+lb(2)+both(lb(3))+lb(4)+w('d')+both(pb(2))+lb(1)+w('e')+lb(2)+w('a')
    def make(raw):
        return pos.align(ET.fromstring('<body><p>'+raw+'</p></body>'))
    _,_,c,rec=make(a+b)
    assert c['replicated_pb']==c['replicated_lb']==1 and c['repeated_line_label']==4
    x,y=[r[-1] for r in rec]
    assert len(x)==5 and len(y)==4 and len(y.keys()-x.keys())==0
    assert len(set(t for ids in x.values() for t in ids))==7
    for raw in (a+b.replace(pb(2),pb(1)),a+b.replace(lb(3),lb(7),1)):
        try:
            make(raw)
        except AssertionError:
            continue
        raise AssertionError('ambiguous fixture accepted')
    try:
        pos.common({(0,1,2):[(1,'a')]},{(0,1,2):[(2,'a')]})
    except AssertionError:
        return
    raise AssertionError('distinct positions merged')


def inventions():
    XML()
    for n in range(1,9):
        for k in range(1,n+1):
            g=m.absence(n,k)
            draws=list(combinations(range(n),k))
            for t in range(n+1):
                assert g(t)==sum(min(d)>=t for d in draws)/len(draws)
    # Same facsimile form in two different cells. Includes zero weights
    # (initials, short lines), tied values, singleton and held-page refits.
    def make(a,b,c,d,e):
        return {0:[[(a,'x'),(b,'x'),(c,'y')]],1:[[('z','j'),(d,'y'),(e,'x')]],2:[[('a','t')]]}
    cases=[make(*t) for t in product('ab',repeat=5)]
    cases.append({0:[[('j','x'),('a','x'),('b','x'),('a','y')],[('o','g'),('o','g'),('o','g')]],
                  1:[[('a','y'),('a','z'),('b','x')]],2:[[('c','g')]]})
    changed=False
    for pages in cases:
        for wide in (False,True):
            z=m.allocation(pages,2,wide)
            audit.references(pages,2,wide,z)
            ex,var,lo,hi=exhaustive(pages,2,wide)
            audit.close(z['expected'][0],ex)
            if not wide:
                audit.close([z['variance'],z['minimum'][0],z['maximum'][0]],[var,lo,hi])
                local=ex
            elif local!=ex:
                changed=True
        rows=m.forecast(pages)
        audit.predictions(pages,rows,m.prediction_summary(rows))
    assert changed
    # One scored page, one singleton. Its only outside token matches the
    # proposed end if the original fit is held fixed after swapping.
    swap={0:[[('i','h'),('c','q'),('a','d')]],1:[[('b','d')]]}
    cross=m.allocation(swap,1,True)
    assert cross['expected'][0]==0 and exhaustive(swap,1,True)[0]==0
    # Frozen-outside shortcut would average 0 and -1.
    assert m.absence(1,1)(1)-m.absence(1,1)(0)==-1
    # One line and two body choices together must have total negative weight -1.
    assert m.slots({0:[[('n','d'),('a','d'),('a','d'),('x','q')]]})[0]=={
        (0,1):F(-1,2),(0,2):F(-1,2),(0,3):1}
    # A shared unique label up to bijection forces zero merge effects.
    unit={0:[[('a','1'),('a','1'),('b','2')]],1:[[('c','3'),('b','2'),('a','1')]]}
    merge=m.merge(unit,[m.fits(unit,j,2) for j in range(3)],m.slots(unit))
    assert merge['fac_minus_dip']['gap'][0]==0 and not any(c['multiple_forms'] for c in merge['alternatives'])
    # Every final form page-private, every body repeated. Full outside draw.
    example={p:[[('i','s'),('a','d'),(x,'d')]] for p,x in enumerate('xyz')}
    z=m.allocation(example,6,False)
    assert z['observed_minus_diplomatic'][0]==1 and z['expected'][0]==0
    r=m.forecast(example)
    t=m.prediction_summary(r)
    audit.predictions(example,r,t)
    assert t['balanced_pages']==3 and t['balanced'][1]['unseen']==3 and t['gain'][0]==0
    # Identical held-page-only cells may never supply their own menu.
    singleton={0:[[('i','y'),('x','a'),('u','a')]],1:[[('z','y')]]}
    assert m.prediction_summary(m.forecast(singleton))['any_pages']==0
    # Full tie, role contrast, all eligible ties resolved lexically.
    test={i:[[('x','y'),('b','m'),('a','m')]] for i in range(4)}
    rows=m.forecast(test)
    audit.predictions(test,rows,m.prediction_summary(rows))
    assert all(z[0]['win']==1 and z[1]['both']==1 for z in rows.values())
    # Gain and loss gate on omission, balanced-page coverage and changes.
    w,l=Counter(predicted=2,changed=2,win=2),Counter(predicted=2,changed=2,loss=2)
    for n,good,expected in [(29,29,'insufficient'),(30,30,'gain'),(30,0,'loss'),(30,15,'mixed')]:
        assert m.prediction_summary({i:[w,w] if i<good else [l,l] for i in range(n)})['decision']==expected
    print('alignment, 33 tiny inventories under both laws, draws, merge and forecasting passed')


def save(name,z):
    root=pos.h.ROOT/'reports/am302_spelling'
    root.mkdir(exist_ok=True)
    raw=(json.dumps(z,sort_keys=True,indent=1)+'\n').encode()
    path=root/(name+'.json')
    if path.exists():
        assert path.read_bytes()==raw
    else:
        with path.open('xb') as f:
            f.write(raw)
    print(name,len(raw),sha256(raw).hexdigest(),flush=True)


def measurement():
    panels,pages,meta=pos.load()
    print('physical alignment verified',flush=True)
    step=m.bridge(panels,pages)
    audit.bridge(panels,pages,step,3000)
    save('bridge',dict(meta=meta,**step))
    failures=[]
    for mode in ('page','work','prediction'):
        try:
            if mode=='prediction':
                rows=m.forecast(pages)
                z=m.prediction_summary(rows)
                audit.predictions(pages,rows,z)
            else:
                wide=mode=='work'
                z=m.allocation(pages,3000,wide)
                audit.references(pages,3000,wide,z)
            save(mode,z)
        except Exception as exc:
            failures.append((mode,type(exc).__name__))
            print(mode,'held',type(exc).__name__,flush=True)
    if failures:
        raise SystemExit(1)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit(2)
    if sys.argv[1]=='invented':
        inventions()
    elif sys.argv[1]=='paired':
        measurement()
    else:
        raise SystemExit(2)
