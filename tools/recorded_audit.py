"""No fitting code. Rebuild orientation, eligibility and fold summaries from metadata and saved logits."""
import math,json,sys,hashlib
from itertools import combinations
from collections import defaultdict
from statistics import median
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/E2416'
sys.path.insert(0,str(ROOT/'tools'))

def unique(pairs):
    d=dict(pairs)
    assert len(d)==len(pairs)
    return d

def read(name):
    return json.loads((OUT/name).read_bytes(),object_pairs_hook=unique)

def agree(x,y):
    if isinstance(x,(list,tuple)):
        assert len(x)==len(y)
        for a,b in zip(x,y):agree(a,b)
    else:assert math.isclose(x,y,rel_tol=0,abs_tol=2e-12)

def avg(vals):
    return [math.fsum(x)/len(x) for x in zip(*vals,strict=True)]

def estimates(rows):
    pool=defaultdict(list)
    for h,y,b,c,p in rows:
        assert y in (0,1) and all(math.isfinite(v) for v in (b,c,p))
        u=[(1-2*y)*z for z in (b,c,p)]
        loss=[(max(0,x)+math.log1p(math.exp(-abs(x))))/math.log(2) for x in u]
        pool[h].append([*loss,*[.5 if x==0 else int(x<0) for x in u],loss[0]-loss[1],loss[2]-loss[1]])
    return {k:avg(pool[k]) for k in sorted(pool)}

def check(rows,r,details):
    v=estimates(rows)
    mean=avg(v.values())
    agree(mean,r['mean'])
    omit={k:avg([x for h,x in v.items() if h!=k]) for k in v}
    a,b=[min(x[j] for x in omit.values()) for j in (6,7)]
    agree([a,b],r['min_drop'])
    flags=[mean[6]>=.01,mean[7]>0,a>0,b>0]
    assert flags==r['criteria'] and all(flags)==r['passed'] and 0<=r['max_gradient']<=1e-8
    if details:
        assert v.keys()==r['sheet'].keys()==r['drop'].keys()
        for k in v:
            agree(v[k],r['sheet'][k])
            agree(omit[k],r['drop'][k])
        rng=np.random.Generator(np.random.PCG64(24162026))
        keys=list(v)
        draws=[avg([v[keys[i]] for i in rng.integers(len(keys),size=len(keys))]) for _ in range(2000)]
        intervals=[[sorted(t)[j] for t in zip(*draws)] for j in (50,1949)]
        agree(intervals,r['ranges'])
    return flags

def interval(k):
    s=1.96**2
    d=1.96*math.sqrt(k*(20-k)/20+s/4)
    return [(k+s/2+e*d)/(20+s) for e in (-1,1)]

def controls():
    table={}
    for law in range(3):
        values=[]
        for rep in range(20):
            d=read('control_%d_%02d.json'%(law,rep))
            assert (law,rep)==(d['law'],d['rep']) and {x[0] for x in d['rows']}==set(range(40))
            v=d['summary']
            check(d['rows'],v,False)
            values.append(v)
        k=sum(x['passed'] for x in values)
        gains=[list(x) for x in zip(*(v['mean'][6:] for v in values))]
        table[str(law)]=dict(passes=k,interval=interval(k),average=avg([v['mean'] for v in values]),
            gain_ranges=[[min(x),median(x),max(x)] for x in gains],
            gates=[sum(x) for x in zip(*(v['criteria'] for v in values))])
    table['qualified']=table['0']['passes']>=16 and table['1']['passes']<=1
    return table

def native():
    import sheet_pair_layouts as s
    d=read('development.json')
    assert d['freeze']==hashlib.sha256((OUT/'freeze.json').read_bytes()).hexdigest()
    zl={x['address']:x for x,_ in s.layout('ZL')}
    it={x['address']:x for x,_ in s.layout('IT')}
    assert len(it)==2978 and len(zl)==2979
    groups=defaultdict(list)
    for i in it:
        if it[i]['rule']!='strict':continue
        x,y=it[i],zl[i]
        assert all(x[k]==y[k] for k in ('side','group','split','sheet','kind','fold'))
        if y['rule'] in ('strict','uncertain'):
            assert ('uncertain_space' in y['flags'])==bool(y['uncertain'])
            groups[x['side'],x['kind'],x['slots']].append(i)
    expected={}
    for g in groups.values():
        for i,j in combinations(sorted(g,key=lambda a:it[a]['source_lines'][0]),2):
            if bool(zl[i]['uncertain'])!=bool(zl[j]['uncertain']):
                expected[i,j]=int('uncertain_space' in zl[i]['flags'])
    assert len(expected)==len(d['rows'])==3035
    rows=[]
    parts=defaultdict(list)
    folds=defaultdict(set)
    for i,j,y,b,c,p in d['rows']:
        assert expected.pop((i,j))==y
        x=it[i]
        a=(x['sheet'],y,b,c,p)
        rows.append(a)
        parts[x['split']].append(a)
        folds[x['sheet']].add(x['fold'])
    assert not expected and len(folds)==43 and all(len(v)==1 for v in folds.values())
    r=d['summary']
    assert set(parts)==set(r['splits'])=={'train','validation'}
    for k,v in parts.items():agree(avg(estimates(v).values()),r['splits'][k])
    assert len(r['fits'])==5
    for fold in r['fits']:
        assert len(fold)==3
        for model in fold:
            assert model['max_gradient']<=1e-8 and len(model['validation'])==4
            assert min(zip(model['validation'],[-.001,-.01,-.1,-1]))[1]==-model['penalty']
    flags=check(rows,r,True)
    assert controls()==read('calibration.json')
    return dict(development=hashlib.sha256((OUT/'development.json').read_bytes()).hexdigest(),
       pairs=len(rows),sheets=len(folds),criteria=flags,calibrated=read('calibration.json')['qualified'],
       screen=all(flags),usable=all(flags) and read('calibration.json')['qualified'])

if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    if sys.argv[1:]==['controls']:
        result=controls()
        name='calibration.json'
    elif sys.argv[1:]==['development']:
        result=native()
        name='audit.json'
    else:raise ValueError
    if (OUT/name).exists():assert read(name)==result
    else:
        with (OUT/name).open('x') as f:json.dump(result,f,indent=2)
    print(result)
