"""Historical documentary confounding, no plates opened."""
from pathlib import Path
import sys,json,csv,hashlib
from collections import Counter
from itertools import combinations
sys.path.insert(0,str(Path(__file__).resolve().parent))
R=Path(__file__).resolve().parents[1]
def get(p,h):
    b=(R/p).read_bytes()
    assert hashlib.sha256(b).hexdigest()==h
    return b.decode('utf-8-sig').splitlines()
if not __debug__:raise SystemExit(2)
roster=list(csv.DictReader(get('reports/herb_contrast/plates.csv','4ef804ef546ba1765cc019749d6bf966e3afbba1096fa957fb5fa388ebd63e01')))
prior=json.loads('\n'.join(get('reports/plant_document_keys.json','5f5e3d7f14182aad0fad60d69ea4ae2cea1ecc21c798e787924c42e678ccc1fc')))
reed=get('literature/raw/PlantTrait_20261221/45676-h.htm','43731f9f160481ddcf2bb3964577868d6c0186a358402a42a8905e3f94b9a3ce')
assert 'Rudbeckia hirta' in reed[4430] and 'Single, large flowers' in reed[4435] and 'each stem' in reed[4436]
assert 'florets' in reed[4440] and 'rays' in reed[4442]
def book(i,h):return get(f'literature/raw/Flora_20261221/{i}.txt',h)
a=book(72056,'3e61b0b0e78137fccac4e8d89bfc5d333d993509492844ad75d984e5bacb24c2')
b=book(56288,'dd137e7dbc65041f3d8873bce68f8fe5fbf6c0bc014a56aad87b2568a4b9a36e')
c=book(73825,'fb65958f7e90e7c4c8a7a54f0e90c192308ce6a20d64b24339eba4152885a550')
g=book(39423,'642af56a273f58ff6c3000a0ef71b25ec86c9d5da63834f9d9db48ea6589d6ed')
u=book(47971,'e0de382de4f160ca480952368cee8ba5696a07bad0153f1183ab3bb832c2fc16')
z=book(47339,'06b199af937056813a4ec013e33908b11e3319b382a1fdf60398556ce9aacd65')
assert 'single large heads' in g[18817] and 'R. h' in g[18815]
assert 'one or a few' in u[14905] and 'Rudbeckia hirta' in u[18804]
assert 'Rudbeckia hirta' in z[2435] and 'two or three heads' in c[4716]
assert 'Satterlee' in a[18].title() and 'FITZ GIBBON' in b[15]
assert 'Rudbeckia hirta' in a[412] and 'Rudbeckia hirta._ Composite Family' in a[5306]
assert a[5374].strip()=='PLATE LV' and 'R. hirta' in a[5376]
assert [(r['name'],r['single'],r['text']) for r in roster if r['book']=='D' and r['plate']=='LV']==[('rudbeckia hirta','True','mixed')]
support={'Composite':(4202,[3808,5412,5516,5584,6750,7456]),'Saxifrage':(3151,[3925]),
    'Lily':(9187,[6905]),'Birthwort':(8513,[8730]),'Heath':(6047,[2764]),'Pitcher-plant':(935,[7501])}
keys=[]
for r in roster:
    if r['single']!='True' or r['text'] not in ('cluster','solitary'):continue
    n=r['name']
    (family,heading,line),=[(k,i,l) for k,(i,lines) in support.items() for l in lines
                 if n+'._' in a[l-1].lower() and k+' Family' in a[l-1]]
    i=int(r['flora'])
    assert n+'._' in c[i-1].lower() and heading<i
    if family=='Pitcher-plant':
        assert 'SARRACENIACE' in b[2031] and 'SARRACENIACE' in c[heading-1]
    else:assert c[heading-1]==family.upper()+' FAMILY.'
    assert r['adapted']=='False' and 'PLATE '+r['plate'] in (a if r['book']=='D' else b)[int(r['caption'])-1]
    keys.append(dict(name=n,book=r['book'],plate=r['plate'],artist='Satterlee' if r['book']=='D' else 'Fitz Gibbon',
           family=family,genus=n.split()[0],Dana=line,flora_heading=heading,entry=i,
           Reed=any((x['name'] or '').lower()==n for x in prior['guide']),Blanchan=n.capitalize() in prior['entries'],
           linked=bool(r['prior_Reed']),axillary=r['terminal_and_axillary'],label=r['text']))
assert len(keys)==len({x['name'] for x in keys})==len({(x['book'],x['plate']) for x in keys})==11
def lookup(x,k,omit):
    y=Counter(v['label'] for v in keys if v[k]==x[k] and (v!=x or not omit))
    return (y['cluster']>y['solitary'])-(y['cluster']<y['solitary'])
for k in ['family','book','artist','genus','Reed','Blanchan','linked']:
    print(k,Counter((x[k],x['label']) for x in keys))
    for left in (False,True):
        print(Counter(lookup(x,k,left)*(1 if x['label']=='cluster' else -1) for x in keys))
for family in [None,*support]:
    remaining=[x for x in keys if x['family']!=family]
    contrast=[(x,y) for x,y in combinations(remaining,2) if x['label']!=y['label'] and x['book']==y['book']]
    assert not any(x['family']==y['family'] for x,y in contrast)
    print('omit',family,len(contrast),Counter(x['label'] for x in remaining))
with (R/'reports/passage/families.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=keys[0],lineterminator='\n')
    w.writeheader()
    w.writerows(keys)
