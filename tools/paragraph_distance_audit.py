"""Independent E2414 replay from projected lines. No imported admission or scoring routines."""
from fractions import Fraction
from collections import defaultdict
import math,random
dirs=('earlier','later')

def eligible(lines):
    q={r.key:r for r in lines}
    assert len(q)==len(lines)
    keep={}
    for (page,i),r in q.items():
        a=[q.get((page,i+j)) for j in range(-2,3)]
        if None in a or any(not z.ok or z.zone!=r.zone for z in a):
            continue
        if any(z.serial!=r.serial-2+j or z.sheet!=r.sheet for j,z in enumerate(a)):
            continue
        if any(z.loc not in {'+','*'} for z in a[1:]):
            continue
        if [z.opening for z in a[1:]]!=[z.end for z in a[:-1]] or sum(z.opening for z in a[1:])!=1:
            continue
        if min(len(a[k].ids) for k in [0,2,4])<2:
            continue
        later=a[4].opening or a[3].opening
        keep[r.key]=(r.sheet,'earlier' if later else 'later',a[0 if later else 4],a[4 if later else 0])
    return keep

def edit(a,b):
    if a==b:
        return False
    if len(a)==len(b):
        i=0
        while a[i]==b[i]:
            i+=1
        return a[i+1:]==b[i+1:]
    a,b=sorted([a,b],key=len)
    return len(b)==len(a)+1 and any(b[:i]+b[i+1:]==a for i in range(len(b)))

def verify(layout,bank,out,near=False,subset=None):
    key=layout[0].view
    check=eligible(layout)
    sums=defaultdict(list)
    for center,(h,d,x,y) in check.items():
        if subset is not None and center not in subset:
            continue
        a=bank[key,center]
        both=[]
        for z in (x,y):
            b=bank[key,z.key]
            hit=sum((edit(u,v) if near else u==v) for u in a for v in b)
            both.append((hit,len(a)*len(b)))
        sums[h,d].append(both)
    hh=sorted({h for h,d in sums})
    assert len(hh)==out['sheets'] and sum(map(len,sums.values()))==out['windows']
    detailed='directions' in out
    def close(a,b):
        assert (a is b if None in [a,b] else abs(a-b)<1e-9)
    def compare(r,obs):
        assert obs['windows']==len(r)
        for i,k in enumerate(('hits','offers')):
            assert obs[k]==[sum(x[j][i] for x in r) for j in range(2)]
    parts={}
    for hd,items in sums.items():
        parts[hd]=[sum(Fraction(*p[j]) for p in items)*1000/len(items) for j in range(2)]
        if detailed:
            z=out['by_sheet'][hd[0]][hd[1]]
            compare(items,z)
            a,b=parts[hd]
            close(z['same'],a)
            close(z['across'],b)
            close(z['delta'],a-b)
    def mean(vals):
        return sum(vals)/len(vals) if vals else None
    def average(skip):
        pair=[]
        for d in dirs:
            a=[v[0]-v[1] for (h,k),v in parts.items() if h!=skip and k==d]
            pair.append(mean(a))
            if detailed and skip is None:
                r=out['directions'][d]
                if not a:
                    assert r is None
                    continue
                assert len(a)==r['sheets']
                compare([z for (h,k),l in sums.items() if k==d for z in l],r)
                for j,name in enumerate(['same','across']):
                    close(r[name],mean([v[j] for (h,k),v in parts.items() if k==d]))
                close(r['delta'],pair[-1])
        return pair+[mean(pair) if None not in pair else None]
    main=average(None)
    drops={h:average(h) for h in hh}
    for a,b in zip(main,out['means']):
        close(a,b)
    if detailed:
        for h in hh:
            for a,b in zip(drops[h],out['drop'][h]):
                close(a,b)
    good=[r[-1] for r in drops.values() if r[-1]!=None]
    assert out['undefined']==len(hh)-len(good)
    close(out['low'],min(good,default=None))
    close(out['high'],max(good,default=None))
    if not near:
        assert out['call']==(all(v!=None and v>0 for v in main) and main[-1]>=1 and
                             all(r[-1]!=None and r[-1]>0 for r in drops.values()))
    if 'ranges' in out:
        gen=random.Random(24141221)
        vals=[[float(a-b) if (h,d) in parts else None for h in hh for a,b in [parts.get((h,d),(0,0))]] for d in dirs]
        results=[[],[],[]]
        for _ in range(4000):
            pick=[int(gen.random()*len(hh)) for h in hh]
            z=[]
            for j in range(2):
                a=[vals[j][i] for i in pick if vals[j][i]!=None]
                if a:
                    z.append(sum(a)/len(a))
                    results[j].append(z[-1])
            if len(z)==2:
                results[2].append(sum(z)/2)
        for a,z in zip(results,out['ranges']):
            assert len(a)==z[0]
            if a:
                a.sort()
                close(a[(len(a)-1)//40],z[1])
                close(a[(39*len(a)-1)//40],z[2])
