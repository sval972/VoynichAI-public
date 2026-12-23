"""Read only three already public numerical products. Emit counts, never addresses."""
from pathlib import Path
import hashlib
import json
import re
from collections import defaultdict

def read(path, pin):
    data=(Path('results/preparation/phase1')/path).read_bytes()
    assert hashlib.sha256(data).hexdigest()==pin
    return json.loads(data)

# Identical collation spans and page-to-sheet formula as the structural inventory.
SPANS={**{q:(8*q-7,8*q) for q in range(1,8)},8:(57,66),9:(67,68),10:(69,70),
       11:(71,72),12:(73,74),13:(75,84),14:(85,86),15:(87,90),16:(91,92),
       17:(93,96),18:(97,98),19:(99,102),20:(103,116)}


def sheet(p):
    n=85 if p=='fRos' else int(re.fullmatch(r'f(\d+)[rv]\d*',p)[1])
    (q,a,b),=[(q,a,b) for q,(a,b) in SPANS.items() if a<=n<=b]
    return (q,min(n-a,b-n)+1)


def run():
    assert __debug__
    counts=read('separated_line_attrition.json','20c381aed9fb824e01af232c7a729ff580e0104540d39fff3d6683f224be89d1')
    frame=read('passage_width_bounds.json','5e42dfd8a8f928f14e8c4a009062f0ef0439785505e39d6810e735f4ca0c5d05')
    roster=read('actual_line_geometry/roster.json','b3e473d9c2c5cc535112541f80259942459f553171152866e4024379c2c7026d')['rows']
    assert len(roster)==209 and len(frame)==169
    assert all(set(r)=={'reading','group'} for r in frame.values())
    group_sheet=defaultdict(set)
    for p,r in frame.items():
        group_sheet[r['group']].add(sheet(p))
    assert len(group_sheet)==74 and all(len(v)==1 for v in group_sheet.values())
    print('outer sides/groups/sheets',len(frame),len(group_sheet),len(set(map(sheet,frame))))
    ids,owners={},{}
    for r in roster:
        p=r['page']
        assert frame[p]['group']==r['group']
        assert owners.setdefault(sheet(p),r['sheet'])==r['sheet']
        assert ids.setdefault(r['locator'],p)==p
    assert len(set(owners.values()))==len(owners)
    it,zl=({r['locator'] for r in roster if r['witness']==w} for w in ('IT','ZL'))
    assert (len(it),len(zl),len(it&zl))==(163,46,44)
    def metrics(tally):
        pages={p for p,c in tally.items() if c}
        return (sum(tally.values()),len(pages),len({frame[p]['group'] for p in pages}),len(set(map(sheet,pages))))
    def amount(v):
        a=v['EVA']
        n=a['measured_lines']+a['unmeasured_lines']
        assert n==v['STA']['measured_lines']+v['STA']['unmeasured_lines']
        return n
    for view,allowed in zip(('IT','ZL','paired','union'),(it,zl,it&zl,it|zl)):
        before={}
        for p,d in frame.items():
            a,b,c=(amount(d['reading'][k]) for k in ('IT','ZL','paired'))
            assert c<=min(a,b)
            before[p]=c if view=='paired' else a+b-c if view=='union' else amount(d['reading'][view])
        after=defaultdict(int)
        for k in allowed:after[ids[k]]+=1
        assert all(n<=before[p] for p,n in after.items())
        print(view,'lines / sides / groups / sheets',metrics(before),metrics(after))
    assert 483+1779+156+28+457+76==2979
    assert 483+517+295+1684==2979 and 1684-1362==322
    for w,c in counts.items():
        P=c['protected_only']+c['both']
        Q=c['quality_only']+c['both']
        assert P==2512 and P+Q-c['both']+c['survives']==c['ordinary']
        assert P-c['multiple_protections']==1258
        assert sum(c[k] for k in ('E2401','E2402','gallows','Parisel','GC','copy','f1r-early'))==3875
        print(w,'protection union, quality union, intersection, remaining',P,Q,c['both'],c['survives'])
        for part,masks,n,m,other in [('protection',['Parisel','gallows','E2402','E2401','GC','copy','f1r-early'],P,c['multiple_protections'],Q),
                                     ('quality',['outside_E2359_strict','line_role','structure','boundary'],Q,c['multiple_quality'],P)]:
            for k in masks:
                x=c.get(k,0)
                # Bounds on rows covered only by k inside this family, and passing the other family.
                lo=max(0,x-m,n-sum(c.get(j,0) for j in masks if j!=k))
                hi=min(x,n-m,n-max(c.get(j,0) for j in masks if j!=k))
                assert 0<=lo<=hi
                print(w,k,'hits',x,'only in family',lo,hi,'also pass other',max(0,lo-c['both']),min(hi,c['ordinary']-other-c['survives']))


if __name__=='__main__':
    run()
