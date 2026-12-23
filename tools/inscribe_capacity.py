"""Address-only capacity on E2423 admission metadata. No wording comparison."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
from functools import lru_cache
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/inscription_transfer'
CODES='L0 La Lc Lf Ln Lp Ls Lt Lz'.split()

def match(strata,loose=False):
    def fit(a,b):
        return all((x==y and x is not None) or (loose and None in (x,y)) for x,y in zip(a,b,strict=True))
    E=[(h,g) for h,g in combinations(sorted(strata),2) if
       any(fit(x,y) for x in strata[h] for y in strata[g])]
    @lru_cache(None)
    def solve(nodes):
        if len(nodes)<2:return 0
        h,*rest=nodes
        return max([solve(tuple(rest))]+[1+solve(tuple(x for x in rest if x!=k)) for k in rest if (h,k) in E])
    best=solve(tuple(sorted(strata)))
    exact=max(i for i in range(len(strata)//2+1) if any(
        len(set(v for pair in pick for v in pair))==2*i for pick in combinations(E,i)))
    assert best==exact
    return best

def bounds(rows):
    n=Counter(h for h,s,m in rows)
    d=defaultdict(set)
    for h,s,m in rows:d[h].add((s,m))
    out={'records':len(rows),'sheets':len(d),'distribution':sorted(
        [[h,s or '?',m or '?',v] for (h,s,m),v in Counter(rows).items()])}
    for loose in (False,True):
        before=match(d,loose)
        drops={h:match({g:y for g,y in d.items() if g!=h},loose) for h in sorted(d) if n[h]==max(n.values())}
        assert all(before-1<=i<=before for i in drops.values())
        out['optimistic' if loose else 'verified']=dict(pairs=before,omit_largest=drops)
    return out

def check():
    example=[('h1','A','1'),('h1','B','1'),('h2','A','1'),('h3','B','1'),('h4',None,'1')]
    a=bounds(example)
    assert a['verified']==dict(pairs=1,omit_largest={'h1':0}) and a['optimistic']['pairs']==2
    assert bounds([])['verified']['pairs']==0
    a=bounds(example[:1]*4+example[2:3]*4)
    assert a['verified']==dict(pairs=1,omit_largest={'h1':0,'h2':0})
    assert match({'a':{('H',None)},'b':{('H',None)}})==0

def inventory():
    raw=(OUT/'support.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==json.loads((OUT/'lock.json').read_bytes())['reports/inscription_transfer/support.json']
    records=json.loads(raw)['labels']
    views={}
    for w in ('IT','ZL'):
        v={}
        for r in records[w]:
            if r['rule']!='admitted':continue
            assert r['loc'] not in v and r['subtype'] in CODES
            v[r['loc']]=r['subtype'],r['sheet'],r['section'],r['hand']
        views[w]=v
    a,b=views.values()
    common=a.keys()&b.keys()
    assert all(a[k]==b[k] for k in common)
    views['either']=a|b
    views['common']={k:a[k] for k in common}
    data={}
    for t in CODES:
        data[t]={w:bounds([(h,s,m) for r,h,s,m in v.values() if r==t]) for w,v in views.items()}
    return data

if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['test'],['save'],['verify'])
    check()
    if sys.argv[1]!='test':
        result=inventory()
        for t,row in result.items():
            print(t,[(w,v['records'],v['sheets'],v['verified']['pairs'],list(v['verified']['omit_largest'].values()),
                      v['optimistic']['pairs'],list(v['optimistic']['omit_largest'].values())) for w,v in row.items()])
        p=OUT/'capacity.json'
        if sys.argv[1]=='save':
            with p.open('x',newline='\n') as out:print(json.dumps(result,sort_keys=True,indent=1),file=out)
        assert result==json.loads(p.read_bytes())
    print('PASS')
