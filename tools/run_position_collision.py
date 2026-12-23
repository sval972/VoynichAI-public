"""Negative control only. Read frozen E2414 geometry and invented receipts, no manuscript outcomes."""
import json,hashlib
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import mean,stdev

ROOT=Path(__file__).resolve().parents[1]
def read(k,d):
    b=(ROOT/'reports/paragraph_distance'/k).read_bytes()
    assert hashlib.sha256(b).hexdigest()==d
    return json.loads(b)

def tag(r,i):
    return r['n']//4,r['opening'],r['end'],3*i//r['n']

def overlap(x,y):
    a,b=[Counter(tag(r,i) for i in r['ids']) for r in (x,y)]
    num=sum(a[t]*b[t] for t in a)
    # Independent enumeration of every admissible pair.
    exact=0
    if x['n']//4==y['n']//4 and (x['opening'],x['end'])==(y['opening'],y['end']):
        for i,j in product(x['ids'],y['ids']):
            def part(n,k):return (3*k>=n)+(3*k>=2*n)
            exact+=part(x['n'],i)==part(y['n'],j)
    assert exact==num
    return F(num,a.total()*b.total())

def toy():
    # Each word has 1280 equally likely tickets. 13 tickets per common word would be incorrect.
    # 7/20 of 1280 assigned to 64 common words, 13/20 assigned to eight class words.
    def tickets(group):
        return [(-1,i) for i in range(64) for _ in range(7)]+[(group,i) for i in range(8) for _ in range(104)]
    hit=[]
    for g in [0,1]:
        hit.append(F(sum(x==y for x in tickets(0) for y in tickets(g)),1280**2))
    assert hit[1]==F(7,20)**2/64 and hit[0]-hit[1]==F(13,20)**2/8
    # Five-line example and its mirror.
    def row(opening=False,end=False):
        return dict(n=6,opening=opening,end=end,ids=[1,2,3,4])
    # Cut between fourth and fifth. Same flank and center are middles, far flank is an opener.
    x=row()
    assert overlap(x,x)==F(3,8) and overlap(x,row(True))==0 and overlap(x,row(end=True))==0
    return 1000*(hit[0]-hit[1])*overlap(x,x)

def compute(g):
    ix={(r['page'],r['number']):r for r in g}
    groups=defaultdict(list)
    for (p,i),c in ix.items():
        rows=[ix.get((p,j)) for j in range(i-2,i+3)]
        if not all(r and r['ok'] and r['zone']==c['zone'] and r['serial']==c['serial']+j-2 for j,r in enumerate(rows)):continue
        if not all(r['loc'] in ['+','*'] and r['opening']==z['end'] for z,r in zip(rows,rows[1:])):continue
        if sum(r['end'] for r in rows[:4])!=1 or min(len(r['ids']) for r in rows[::2])<2:continue
        a,b=rows[0],rows[-1]
        later=bool(rows[0]['end'] or rows[1]['end'])
        if later:a,b=b,a
        groups[later,c['sheet']].append((overlap(c,a),overlap(c,b)))
    per={}
    for k,v in groups.items():
        per[k]=list(map(mean,zip(*v)))
    ans=[]
    for d in (0,1):
        sums=[v for (k,h),v in per.items() if d==k]
        ans.append(list(map(mean,zip(*sums))))
    ans.append(list(map(mean,zip(*ans))))
    return ans,sum(map(len,groups.values())),len({h for d,h in groups})

if __name__=='__main__':
    if not __debug__:raise SystemExit(2)
    geo=read('geometry.json','50728cc3e9d0be000e34b462faade78cc456d603fedb7c822e087083c1f9370c')
    draws=read('geometry_draws.json','e0cb60570ff7de9d4e707bbbba3b36932ce994b445659b86584a3caddd5461a6')
    assert len(draws)==20
    print('Invented example',toy(),float(toy()))
    for w in ['IT','ZL']:
        ans,n,h=compute(geo[w])
        assert all((v[w]['windows'],v[w]['sheets'])==(n,h) for v in draws)
        for j,(a,b) in enumerate(ans):
            s=[v[w]['means'][j] for v in draws]
            expected=F(1000)*F(13,20)**2*(a-b)/8
            print(w,j,'class overlap within/across, expected, simulated mean and sample SD',
                  *[round(float(k),6) for k in (a,b,expected,mean(s),stdev(s))])
    print('paired calls',sum(v['both'] for v in draws))
