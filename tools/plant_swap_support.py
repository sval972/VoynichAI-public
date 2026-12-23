"""Count structural opportunities without retrieving words or images."""
from pathlib import Path
from collections import defaultdict,Counter
from itertools import product,combinations
from math import prod
from fractions import Fraction as F
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sheet_pair_layouts import read,PIN,scope,need
from sheet_pair_plant_support import checked

OUT=Path(__file__).resolve().parents[1]/'reports/plant_swap_support.json'


def records():
    _,design=scope()
    pages=checked('herbal_geometry.json','fa679a9803eb8eeb23de9208a671cb54038564ff86a8c559d26ac870f959852b')['pages']
    counts=defaultdict(Counter)
    for x in read('exposure',read('coverage',PIN)['exposure']):
        need(design[x['side']][:3]==(x['group'],x['split'],x['sheet']))
        counts[x['side']][x['w']]+=len(x['usable'])
    rows=[]
    mapping={}
    for p in pages:
        if not p['individual_canvas'] or not p['shared_metadata']:
            continue
        k=p['page']
        g,s,h,davis=design[k]
        need(k==g+p['side'] and g=='f'+str(p['leaf']) and p['split']==s)
        need(p['side'] in ('r','v') and p['leaf'] in p['sheet'])
        need(mapping.setdefault(h,p['sheet'])==p['sheet'])
        it,zl=p['records']
        need([it[0],zl[0]]==['IT','ZL'] and it[1:3]==zl[1:3])
        rows.append(dict(page=k,leaf=p['leaf'],face=p['side'],split=s,sheet=h,hand=it[1],
                         variety=it[2],section='H',davis=davis,IT=counts[k]['IT'],ZL=counts[k]['ZL']))
    need(len(rows)==len({r['page'] for r in rows})==80 and len({r['leaf'] for r in rows})==41)
    need(len(mapping)==len(set(map(tuple,mapping.values())))==25)
    return rows


def reasons(a,b):
    why=[]
    for k in ('hand','variety','split','section'):
        if a[k]!=b[k] or a[k] in (None,'?','@','') or k=='variety' and a[k] not in ('A','B'):
            why.append(k)
    for w in ('IT','ZL'):
        if min(a[w],b[w])<1:
            why.append(w)
    return why


def pair(rows):
    block=defaultdict(list)
    for r in rows:
        block[r['sheet'],r['face']].append(r)
    pairs=[]
    omitted={}
    for (h,face),v in sorted(block.items()):
        if len(v)==1:
            omitted[v[0]['page']]=['no corresponding face']
            continue
        a,b=sorted(v,key=lambda r:r['leaf'])
        need(a['leaf']<b['leaf'])
        why=reasons(a,b)
        if why:
            for r in v:
                omitted[r['page']]=why
        else:
            pairs.append(dict(sheet=h,face=face,first=a,second=b,
                         common_davis=a['davis'] in tuple('12345') and a['davis']==b['davis'],
                         imbalance={w:max(a[w],b[w])/min(a[w],b[w]) for w in ('IT','ZL')}))
    # Independent all-pairs check on unordered leaves.
    ok=set()
    for a,b in combinations(rows,2):
        if (a['sheet'],a['face'])!=(b['sheet'],b['face']):
            continue
        if (a['hand']==b['hand'] and a['hand'] not in (None,'?','@','')
            and a['variety']==b['variety'] and a['variety'] in ('A','B')
            and a['section']==b['section']=='H' and a['split']==b['split']
            and all(r[w]>0 for r in (a,b) for w in ('IT','ZL'))):
            ok.add(tuple(sorted([a['page'],b['page']])))
    need(ok=={tuple(sorted([r['first']['page'],r['second']['page']])) for r in pairs})
    need(2*len(ok)+len(omitted)==len(rows))
    return pairs,omitted


def q(n,p,r,t):
    def joint(xs):
        prob=prod(p if v else 1-p for v in xs)
        same=(p if xs[0] else 1-p) if len(set(xs))==1 else 0
        return r*same+(1-r)*prob
    bits=list(product((0,1),repeat=n))
    answer=sum(joint(x)*joint(y)*(1-(1-t*t)**sum(a!=b for a,b in zip(x,y))) for x,y in product(bits,repeat=2))
    # Inclusion-exclusion on informative faces.
    d=2*p*(1-p)
    both=2*((p*p+r*p*(1-p))*((1-p)**2+r*p*(1-p)) + (p*(1-p)*(1-r))**2)
    need(answer==n*t*t*d-(both*t**4 if n==2 else 0))
    return answer


def support(sizes,p,r,t):
    law=[F(1)]
    for n in sizes:
        z=q(n,p,r,t)
        law=[a*(1-z)+b*z for a,b in zip(law+[0],[0]+law)]
    need(sum(law)==1)
    if len(sizes)<=10:
        direct=Counter()
        probs=[q(k,p,r,t) for k in (1,2)]
        for a in product([0,1],repeat=len(sizes)):
            direct[sum(a)]+=prod(probs[n-1] if flag else 1-probs[n-1] for n,flag in zip(sizes,a))
        need(law==[direct[i] for i in range(len(law))])
    return dict(p=str(p),rho=str(r),retention=str(t),tail5=float(sum(law[5:])),tail6=float(sum(law[6:])),
                distribution=[str(x) for x in law])


def checks():
    sample=[dict(page=str(i)+f,sheet='x',leaf=i,face=f,split='train',hand='1',
                 davis='2',variety='A',section='H',IT=1000 if i else 1,ZL=1) for i,f in product(range(2),'rv')]
    both,loss=pair(sample)
    assert len(both)==2 and not loss and both[0]['imbalance']['IT']==1000
    for k,v in [('hand',None),('split','validation'),('ZL',0),('IT',0),('section','C'),('variety','?')]:
        alt=[*sample[:3],sample[3]|{k:v}]
        assert len(pair(alt)[0])==1
    assert len(pair(sample[:2])[0])==0
    assert support([2]*6,F(1,2),1,1)['tail6']==1/64
    assert support([1]*6,F(1,2),0,0)['distribution'][0]=='1'
    assert support([1]*5,F(1,2),0,1)['tail6']==0
    # An ordered design with left long and positive, right short and
    # negative on every sheet attains an extreme rank from position alone.
    assert sum(all(x==1 for x in v) for v in product([0,1],repeat=6))==1
    print('inventions passed')


def main():
    pairs,loss=pair(records())
    sheets=Counter(p['sheet'] for p in pairs)
    secure=Counter(p['sheet'] for p in pairs if p['common_davis'])
    print('faces, sheets, multiplicity, secure both',len(pairs),len(sheets),Counter(sheets.values()),len(secure))
    print('lost sides by joint reason',Counter(tuple(t) for t in loss.values()))
    for x in pairs:
        print(x['sheet'],*[tuple(r[k] for k in ('page','hand','variety','split','IT','ZL','davis')) for r in (x['first'],x['second'])])
    law=[support(list(sheets.values()),p,r,t) for p,r,t in product([F(1,2),F(1,10)],[0,F(1,2),1],[1,F(4,5)])]
    data=json.dumps(dict(pairs=pairs,excluded=loss,law=law),sort_keys=True,indent=1)+'\n'
    if OUT.exists():
        need(OUT.read_bytes()==data.encode())
    else:
        with OUT.open('xb') as f:
            f.write(data.encode())
    for x in law:
        print(x['p'],x['rho'],x['retention'],x['tail5'],x['tail6'])


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in (['check'],['metadata']):
        raise SystemExit(2)
    checks()
    if sys.argv[1]=='metadata':
        main()
