"""Receipt-only concentration and descriptive tables, no fits."""
from pathlib import Path
import math,json,sys
from fractions import Fraction as F
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import solo_frame as a
def leverage(w,plan):
    _,D,_=a.decode(w)
    kept=[(d,p) for d,p in zip(D,plan['full'],strict=True) if p]
    den=Counter(d.sheet for d,p in kept)
    weights=[F(1,len(den)*den[d.sheet]) for d,p in kept]
    assert sum(weights)==1
    ties=sum(x for (_,p),x in zip(kept,weights) if p[0][0]==0)
    impact=Counter();exposed=Counter();pair=Counter();shape=Counter()
    for (d,(votes,src)),weight in zip(kept,weights):
        pair[d.pair]+=weight
        shape[a.shape(d.pair[0])]+=weight
        z=sum(map(F,src.values()))
        for h,x in src.items():
            after=z-F(x)
            orient=(after>0)-(after<0)
            impact[h]+=weight*abs(orient-votes[0])/2
            exposed[h]+=weight
    return list(map(float,[ties,max(pair.values()),max(shape.values()),max(exposed.values()),max(impact.values())]))
def interval(k):
    z=1.96
    c=(k+z*z/2)/(20+z*z)
    d=z*math.sqrt(k*(1-k/20)+z*z/4)/(20+z*z)
    return f'{k} ({max(0,c-d):.3f}–{min(1,c+d):.3f})'
def tables():
    b=['# E2426 | Exposure, diagnostics and controls','',
       'All credit figures weight sheets equally after averaging supported doubles in each sheet. Held cases keep half on ties. Empty means unavailable.',
       '','## Placement sensitivity','',
       '|View|Tied mass|Heaviest pair|Heaviest shape|Maximum mass seeing one source sheet|Maximum score movement from losing one source|',
       '|---|---:|---:|---:|---:|---:|']
    for w,plan in zip(a.V,a.load('predictions')):
        b.append('|'+w+'|'+ '|'.join(f'{v:.5f}' for v in leverage(w,plan))+'|')
    b+=['','The last column bounds absolute movement on the original evaluation weights, giving half if the last source is lost. Each changed sign can move one unit of credit, a tie transition half a unit. A common source need not move all outcomes in the same direction.','',
        '|Reading and diagnostic|Doubles|Sheets|Ties or absent|Credit|','|---|---:|---:|---:|---:|']
    for w in a.V:
        x=a.load('result')[w]
        for k,v in dict(primary=x['primary'],without20=x['reduced'],**x['diagnostic']).items():
            b.append(f'|{w} {k}|{v[0]}|{v[1]}|{v[2]}|'+(f'{v[3]:.5f}' if v[3]!=None else 'empty')+'|')
    b+=['','## Synthetic panels','','Calls out of 20 with Wilson 95% intervals. Last column requires both primary and whole-line screens.','',
    '|Mechanism|IT|ZL|Joint|Joint plus stability|','|---|---|---|---|---|']
    C=a.load('calibration')
    for k in ('strong','fair','single','sheet','weak'):
        t=C[k]
        b.append(f'|{k}|'+ '|'.join(interval(x) for x in [*(t['primary'][w] for w in (*a.V,'both')),t['combined']])+'|')
    b+=['','## Readable streams','','Funnel starts with eligible singles and all double choices, then counts doubles with both labels found, found on one page, found at a common width there. The last count is the supported denominator.','',
    '|Work and mask|Singles|Doubles|Both|Page|Equal n|Sheets|Ties|Credit|Sole source|Possible sign reversals|','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for book in ('Latin','Gothic','Farmer'):
        for w,t in a.load(book).items():
            r=t['inventory'];z=t['results'];f=r['funnel'];n,s,k,y=z['primary']
            assert r['counts'][2]==n
            u=z.get('source',{}).get('summary',{})
            b.append(f'|[{book}]({book}.json) {w}|'+ '|'.join(map(str,[*r['counts'][:2],f.get('both',0),f.get('page',0),n,s,k,
                  f'{y:.5f}' if n else 'empty',u.get('to_unsupported',0),u.get('can_flip',0)]))+'|')
    return '\n'.join(b)+'\n'
if __name__=='__main__':
    p=a.D/'tables.md'
    if sys.argv[1:]==['check']:assert p.read_text(encoding='utf8')==tables()
    else:
        with p.open('x',encoding='utf8',newline='\n') as f:f.write(tables())
