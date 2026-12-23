"""Only previously released metadata. One eligible side per independent sheet."""
import sys,json
from itertools import combinations,product
from collections import Counter,defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ending_frame as f
from plant_swap_support import records

def classify(r):
    if (r['hand'] not in tuple('12345') or r['hand']!=r['davis'] or r['variety'] not in ('A','B')
       or r['section']!='H' or r['split'] not in ('train','validation') or r['face'] not in ('r','v')):return None
    width=min(r['IT'],r['ZL'])//44
    return (r['face'],r['hand'],r['variety'],r['split'],width) if width>=1 else None

def graph(rows):
    assert len(set(v['page'] for v in rows))==len(rows)
    options=defaultdict(set)
    pairs=[]
    edges=defaultdict(list)
    for v in rows:
        s=classify(v)
        if s:options[v['sheet']].add(s)
    for a,b in combinations(rows,2):
        s=classify(a)
        if a['sheet']==b['sheet'] or s is None or s!=classify(b):continue
        key=tuple(sorted([a['sheet'],b['sheet']]))
        pair=dict(sheets=list(key),stratum=list(s),pages=[a['page'],b['page']])
        edges[key].append(len(pairs))
        pairs.append(pair)
    # Select one side on every usable sheet, pair arbitrarily within each stratum.
    mx=max(sum(n//2 for n in Counter(choice).values()) for choice in product(*options.values()))
    # Independently try every combination of unique sheet edges, retaining all maxima.
    best=[]
    for size in range(len(options)//2,-1,-1):
        for pick in combinations(sorted(edges),size):
            if len(set(x for e in pick for x in e))==2*size:
                best.extend(list(t) for t in product(*(edges[e] for e in pick)))
        if best:break
    assert best and all(len(b)==mx for b in best)
    return dict(sides=sum(bool(classify(r)) for r in rows),sheets=len(options),alternatives=pairs,
                edges=len(edges),maximum=mx,maximum_choices=best)

def totals(rows):
    assert len({v['page'] for v in rows})==len(rows)
    by=defaultdict(list)
    for v in rows:by[v['sheet'].split('-')[0]].append(v)
    d={g:graph(group) for g,group in sorted(by.items())}
    total=sum(t['maximum'] for t in d.values())
    return dict(sides=rows,gatherings=d,maximum=total,omit={g:total-t['maximum'] for g,t in d.items()})

def test():
    def face(h,i,k):
        return dict(sheet=h,page=h+'p'+str(i),hand='1',davis='1',variety='A',section='H',
                    split='train',face=k,IT=50,ZL=44)
    a=face('q1-1',0,'v')
    for k,v in [('ZL',43),('IT',43),('hand',None),('davis','2'),('variety','?'),('face',None),('split','?')]:
        assert classify(a|{k:v}) is None
    b=face('q1-2',0,'v')
    assert not graph([a,b|dict(IT=88,ZL=88)])['maximum']
    assert totals([a,face('q2-2',0,'v')])['maximum']==0
    for n in range(6):
        for c in product(('v','r','vr'),repeat=n):
            x=[face('q1-'+str(j),i,k) for j,row in enumerate(c) for i,k in enumerate(row)]
            graph(x)
    assert graph([a,b,face('q1-1',1,'r'),face('q1-3',0,'r')])['maximum']==1
    assert len(graph([a,b,b|dict(page='other')])['maximum_choices'])==2

if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['test'],['save'],['verify'])
    test()
    print('PASS width, missing values, alternate sides, shared sheet, 364 orientation layouts')
    if sys.argv[1]!='test':
        if sys.argv[1]=='save':
            f.pins()
            f.verify('admission.json')
            data=totals(records())
            f.write('visual.json',data)
        d=f.read('visual.json')
        assert d==totals(d['sides'])
        s=d['sides']
        print(len(s),Counter((v['IT']>=44,v['ZL']>=44) for v in s),sum(classify(v)!=None for v in s))
        print('max',d['maximum'],d['omit'])
        for g,v in d['gatherings'].items():print(g,v)
