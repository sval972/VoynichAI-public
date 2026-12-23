"""Address and flag accounting only. No source, image or lexical result reads."""
from pathlib import Path
from collections import defaultdict,Counter
import sys,csv,io,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paragraph_distance as p

def analyze(layout):
    ix={x.key:x for x in layout}
    assert len(ix)==len(layout)
    joins={}
    used=defaultdict(list)
    support=set()
    for (side,i),x in ix.items():
        y=ix.get((side,i+1))
        if y and y.serial==x.serial+1 and y.loc in ('+','*') and y.zone==x.zone and x.ok and y.ok:
            if y.opening==x.end:
                joins[x.key]=int(y.opening)
    for side,i in ix:
        if not all((side,j) in joins for j in range(i-2,i+2)):continue
        if any(len(ix[side,j].ids)<2 for j in (i-2,i,i+2)):continue
        support.add((side,i))
        total=sum(joins[side,j] for j in range(i-2,i+2))
        if total==1:
            for j in range(i-2,i+2):
                used[side,j].append(i)
    return ix,joins,used,support

def run():
    load=lambda k:json.loads((p.OUT/(k+'.json')).read_bytes())
    it,zl=[analyze([p.Row(**x) for x in load('geometry')[w]]) for w in ['IT','ZL']]
    both=it[0].keys()&zl[0].keys()
    print('shared row numbers, difference',len(both),len(it[0].keys()^zl[0].keys()))
    assert all((it[0][k].loc,it[0][k].zone[0])==(zl[0][k].loc,zl[0][k].zone[0]) for k in both)
    for t in (it,zl):
        print(len(t[0]),len(t[1]),sum(t[1].values()),sum(map(len,t[2].values()))//4)
    common=it[1].keys()&zl[1].keys()
    print('shared usable joins',Counter((it[1][k],zl[1][k]) for k in common))
    diff=sorted(k for k in common if it[1][k]!=zl[1][k])
    assert diff==[tuple(x[:2]) for x in load('discordant_joins')]
    rows=[]
    for side,i in diff:
        def part(t):
            x,y=t[0][side,i],t[0][side,i+1]
            return (x.n,y.n),sorted(t[2][side,i])
        (a,b),c=part(it)
        (x,y),d=part(zl)
        rows.append(dict(side=side,after=i,label=it[0][side,i].label,sheet=it[0][side,i].sheet,
                         marked_in='IT' if it[1][side,i] else 'ZL',IT_widths=f'{a}/{b}',ZL_widths=f'{x}/{y}',
                         identical_widths=(a,b)==(x,y),IT_centers=' '.join(map(str,c)),ZL_centers=' '.join(map(str,d)),
                         shared_pre_mark_eligibility=sum((side,j) in it[3] and (side,j) in zl[3] for j in range(i-1,i+3))))
        assert not set(c)&set(d)
    for k in ('side','sheet','label','marked_in','identical_widths','shared_pre_mark_eligibility'):
        print(k,len(set(r[k] for r in rows)),Counter(r[k] for r in rows) if k not in ('side','sheet') else '')
    print('enrollment IT and ZL',Counter((bool(r['IT_centers']),bool(r['ZL_centers'])) for r in rows))
    print('used / identical widths',Counter((r['marked_in'],r['identical_widths']) for r in rows if r['IT_centers'] or r['ZL_centers']))
    file=io.StringIO()
    out=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
    (p.OUT/'join_audit.csv').write_bytes(file.getvalue().encode())

if __name__=='__main__':
    assert __debug__
    run()
