"""Independent role accounting from supplied ordinary features. Main runs inventions only."""
from pathlib import Path
from random import Random
from collections import defaultdict,Counter
from statistics import mean
from itertools import permutations
from math import log2
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run_position_controls as m
import run_position_scope as q

def same(a,b):
    assert a==b if a is None or b is None else abs(a-b)<1e-10

def C(n,i):
    assert 1<=i<=n-2
    return (i if i<3 else 3,n-i-1 if i>n-4 else 3)

def independent(bank,train):
    freq=Counter()
    mass=Counter()
    for r in train:
        for i,x in bank[r.key].items():
            for k in ['G',str(r.n),C(r.n,i)]:
                freq[k,x]+=1
                mass[k]+=1
    def lp(x,k):
        a=freq['G',x]+1
        b=mass['G']+5000
        if k=='G':return log2(a/b)
        return log2((freq[k,x]*b+32*a)/((mass[k]+32)*b))
    return lp

def audit(w,rows,bank,out,original):
    rngs={}
    ordinary=sorted([r for r in rows if r.cut==0],key=lambda r:(r.page,r.num))
    templates=[]
    slots=Counter()
    for t in rows:
        if not t.cut:continue
        a=t.cut
        b=t.n-a
        L=[i for i in t.use if i<a]
        R=[i for i in t.use if i>a]
        assert L and R and all(0<i<a-1 or a<i<t.n-1 for i in t.use)
        def candidates(n,indices):
            return [r for r in ordinary if r.sheet==t.sheet and t.hand and r.hand==t.hand and n==r.n and
                    not set(indices).difference(bank[r.key])]
        long=candidates(a+b,L+R)
        left=candidates(a,L)
        right=candidates(b,[i-a for i in R])
        pairs=[(r,s) for r in left for s in right if r!=s]
        assert [len(long),len(left),len(right),len(pairs)]==original['pools'][t.page+'.'+str(t.num)]
        if long and pairs:
            templates.append((t,L,R,long,pairs,left,right))
        for label in ['admitted']+(['supported'] if long and pairs else []):
            for j,I in enumerate((L,R)):
                slots[label,j,0]+=len(I)
                slots[label,j,1]+=sum((a-1-i if not j else i-a)<3 for i in I)
    for k,v in out['geometry'].items():
        for j,d in enumerate(v['halves']):
            assert (slots[k,j,0],slots[k,j,1])==(d['slots'],d['moving'])
    assert len(templates)==original['census']['supported_total']
    diag=defaultdict(lambda:defaultdict(list))
    for h in {r.sheet for r in ordinary}:
        lp=independent(bank,[r for r in ordinary if r.sheet!=h])
        rngs[h]=lp
        for r in ordinary:
            if r.sheet!=h:continue
            by=defaultdict(list)
            for i,x in bank[r.key].items():
                pos=C(r.n,i)
                v=lp(x,pos)
                z=[v-lp(x,'G'),v-lp(x,str(r.n)),mean(v-lp(y,pos) for y in bank[r.key].values())]
                label={(1,1):'both'}.get(pos,'penultimate' if pos[1]==1 else 'second' if pos[0]==1 else 'deeper')
                for k in ('all','length%d'%r.n,label):by[k].append(z)
            for k,s in by.items():diag[k][h].append(s)
    assert diag.keys()==out['positions'].keys()
    for k,d in diag.items():
        v=out['positions'][k]
        assert (len(d),sum(map(len,d.values())),sum(len(r) for g in d.values() for r in g))==(v['sheets'],v['rows'],v['slots'])
        for i in range(3):
            sheets={h:mean(mean(t[i] for t in r) for r in g) for h,g in d.items()}
            for h,x in sheets.items():same(x,v['per_sheet'][h][i])
            same(mean(sheets.values()),v['bits'][i])
    for code in ['CC','RR','RC','CR']:
        reports=out['cases'][code]
        calls=Counter()
        reused=Counter()
        for i in range(200):
            groups=defaultdict(list)
            seen=Counter()
            for t,L,R,long,pairs,left,right in templates:
                rg=Random('RunRole20261221/%s/%d/%s/%d/%s'%(w,i,t.page,t.num,code))
                def pick(x):return x[rg.randrange(len(x))]
                if code=='CC':
                    r=pick(long)
                    pair=r,r
                elif code=='RR':pair=pick(pairs)
                elif code=='CR':pair=pick(long),pick(right)
                else:pair=pick(left),pick(long)
                seen.update({x.key for x in pair})
                scores=[]
                lp=rngs[t.sheet]
                for j,ix in enumerate([L,R]):
                    z=[]
                    for a in ix:
                        u=a if j==0 else a-t.cut
                        key=a if code[j]=='C' else u
                        x=bank[pair[j].key][key]
                        z.append(lp(x,C(t.n-t.cut if j else t.cut,u))-lp(x,C(t.n,a)))
                    scores.append(mean(z))
                groups[t.sheet].append(scores)
            reused.update(seen)
            p=reports['panels'][i]
            assert p['distinct']==len(seen) and p['uses']==seen.total() and max(seen.values(),default=0)==p['peak']
            if not groups:
                assert p['call']=='?'
                calls['?']+=1
                continue
            totals={h:mean((a+b)/2 for a,b in rs) for h,rs in groups.items()}
            a,b=[mean(mean(v[j] for v in rs) for rs in groups.values()) for j in (0,1)]
            for x,y in zip(p['means'],[a,b,mean(totals.values())]):same(x,y)
            drops=[(sum(totals.values())-v)/(len(totals)-1) if len(totals)>1 else None for v in totals.values()]
            for h,x in zip(totals,drops):same(x,p['drops'][h])
            call='?'
            for sgn,k in [(1,'R'),(-1,'C')]:
                if len(totals)>1 and all(z*sgn>1.e-12 for z in drops+[a,b]):call=k
            assert p['call']==call
            calls[call]+=1
        assert calls==reports['calls'] and Counter(reused.values())==reports['use_histogram']
        assert reports['passed']==((calls[code[0]]>=160 and calls['R' if code=='CC' else 'C']<=10)
                                   if code in ['CC','RR'] else (calls['R']+calls['C']<=10))

def fixtures(mode):
    rows=[]
    bank={}
    for h in 'abcd':
        for i,n in enumerate([3,3,6,6]):
            r=q.Row(h,i,h,'1','train',n,0,tuple(range(1,n-1)))
            rows.append(r)
            words={}
            for j in range(n):
                if mode=='position':v='abc'[min(j,n-j-1)-1] if n==6 else 'd'
                elif mode=='width':v='a' if n==3 else 'b'
                elif mode=='drift':v='a' if j*2<n-1 else 'b' if j*2==n-1 else 'c'
                elif mode=='edge' and j in [0,n-1]:v='d' if n==3 else 'e'
                else:v='a'
                if j in r.use:words[j]=(v,v,1)
            bank[r.key]=words
        rows.append(q.Row(h,5,h,'1','train',6,3,(1,4)))
    plain=[r for r in rows if not r.cut]
    fit={h:m.laws(plain,bank,h) for h in 'abcd'}
    out=dict(geometry=m.geometry(rows),positions=m.diagnostic(plain,bank,fit),cases=m.controls('toy',rows,bank,fit))
    audit('toy',rows,bank,out,q.describe(rows))
    return out

def main():
    for n in range(6,40):
        for a in range(3,n-2):
            for j in range(1,n-1):
                if j in (a-1,a):continue
                r=C(a,j) if j<a else C(n-a,j-a)
                assert (C(n,j)!=r)==(j in [a-3,a-2,a+1,a+2])
    x=[2,7,1,5]
    assert mean(sum(i*t for i,t in enumerate(v)) for v in permutations(x))==sum(range(4))*mean(x)
    for kind in ('position','flat','edge','width','drift'):
        z=fixtures(kind)
        decisions={k:dict(v['calls']) for k,v in z['cases'].items()}
        if kind in ['edge','flat']:assert all(v=={'?':200} for v in decisions.values())
        else:assert decisions=={'CC':{'C':200},'RR':{'R':200},'RC':{'?':200},'CR':{'?':200}}
        if kind=='width':
            assert z['positions']['all']['bits'][0]>0
            same(z['positions']['all']['bits'][2],0)
        print(kind,decisions,z['positions']['all']['bits'])
    print('all approved synthetic role checks passed')

if __name__=='__main__':
    if not __debug__:raise SystemExit(2)
    main()
