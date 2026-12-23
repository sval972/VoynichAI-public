"""Arithmetic on the 372 approved summary rows. No producer or corpus imports."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import gcd, lcm
from pathlib import Path
import csv
import io
import json
import sys

ROOT = Path(__file__).resolve().parents[1]/'reports'
DIMS = ('split','role','band','sheet','gathering')
PANELS = ('strict','spacing','all')
FIELDS = ('rows','offsets',*(x+'_'+r for x in ('IT','ZL','common','neither','discordant') for r in ('lo','hi')))


def unit(numbers, uncertain='ZL'):
    rows,n,b,B,c,C,h,H,a,A,x,X = numbers
    if uncertain!='ZL' or any(type(i)!=int or i<0 for i in numbers):
        raise ValueError('scope or count')
    if not (rows<=n and bool(rows)==bool(n) and b<=B and c<=C and H-h==B-b and A-a==C-c
            and B+c+h+A==n and b+C+H+a==n and x==b+c and X==B+C and X<=n):
        raise ValueError('incoherent endpoints')
    return n,B-c,X-x


def read():
    raw=(ROOT/'cut_inventory/summary.csv').read_bytes()
    if sha256(raw).hexdigest()!='163bcdd89330fca1fc5d544984bf19c3c963d3b5888206e4dbb643771bef2b36':
        raise ValueError('changed table')
    db={p:defaultdict(dict) for p in PANELS}
    for row in csv.DictReader(raw.decode('ascii').splitlines()):
        p,g,v=(row[key] for key in ('population','group','value'))
        z=tuple(int(row[f]) for f in FIELDS)
        n,d,m=unit(z)
        assert n and (m==0 if p=='strict' else m>=z[0] if p=='spacing' else True)
        assert v not in db[p][g]
        db[p][g][v]=z
    assert sum(len(t) for a in db.values() for t in a.values())==372
    for p,t in db.items():
        assert set(t)=={'full',*DIMS,'omit_sheet','omit_gathering'} and list(t['full'])==['all']
        assert set(t['split'])=={'train','validation'}
        for g in DIMS:
            total=t['full']['all']
            assert tuple(map(sum,zip(*t[g].values())))==total
            if g in ('sheet','gathering'):
                assert t[g].keys()==t['omit_'+g].keys()
                for k,z in t[g].items():
                    assert tuple(map(sum,zip(z,t['omit_'+g][k])))==total
        for q,z in t['gathering'].items():
            assert tuple(map(sum,zip(*(v for k,v in t['sheet'].items() if k.partition('-')[0]==q))))==z
    for g in ('full',*DIMS):
        assert db['all'][g].keys()==db['strict'][g].keys()|db['spacing'][g].keys()
        for k,z in db['all'][g].items():
            assert tuple(map(sum,zip(*(db[p][g].get(k,(0,)*len(z)) for p in PANELS[:2]))))==z
    return db


def weights(U,equal):
    if not U or any(n<=0 for n,d,m in U):
        raise ValueError('empty rate')
    if equal:
        L=lcm(*(n for n,d,m in U))
        return [L//n for n,d,m in U],L*len(U)
    return [1]*len(U),sum(n for n,d,m in U)


def pack(w,k,lo,hi,low=False):
    # Minimize (or maximize when low) cost of k accepted marks.
    a=list(lo)
    r=k-sum(a)
    if r<0 or k>sum(hi) or any(i>j for i,j in zip(lo,hi)):
        return None
    for i in sorted(range(len(w)),key=w.__getitem__,reverse=low):
        x=min(r,hi[i]-a[i])
        a[i]+=x
        r-=x
    assert not r
    return a


def envelope(U,k,p=None):
    w,L=weights(U,True)
    lo=[0 if p is None else int(m*p) for n,d,m in U]
    hi=[m if p is None else -int((-m*p)//1) for n,d,m in U]
    out=[]
    for low in (True,False):
        a=pack(w,k,lo,hi,low)
        if a is None:
            return None
        out.append((F(sum((d-x)*v for (_,d,_),x,v in zip(U,a,w)),L),a))
    return out


def ties(U,limit=3000):
    # Solve sum w_i * k_i = sum w_i * d_i by exact modular elimination.
    w,_=weights(U,True)
    z=sum(a*d for a,(_,d,_) in zip(w,U))
    indices=list(range(len(U)))
    steps=[]
    while indices:
        def mod(i):
            g=gcd(*(w[j] for j in indices if j!=i))
            return g//gcd(g,w[i]) if g else U[i][2]+1
        i=min(indices,key=lambda i:U[i][2]//mod(i))
        indices.remove(i)
        steps.append((i,gcd(*(w[j] for j in indices)),sum(w[j]*U[j][2] for j in indices)))
    calls=0
    ans={}
    def search(l,r,k,a):
        nonlocal calls
        calls+=1
        if calls>limit:
            raise OverflowError
        if l==len(steps):
            if not r:
                ans[k]=a
            return
        i,g,h=steps[l]
        for j in range(U[i][2]+1):
            left=r-j*w[i]
            if 0<=left<=h and (not g or left%g==0):
                search(l+1,left,k+j,a|{i:j})
    try:
        search(0,z,0,{})
    except OverflowError:
        return None
    return {k:[a[i] for i in range(len(w))] for k,a in ans.items()}


def omission(U,k,equal,common,clusters=None):
    # Positive sign. Negative is handled by complementing dispositions and signs.
    w,_=weights(U,equal)
    high=[m for n,d,m in U]
    orig=[v*d for v,(_,d,_) in zip(w,U)]
    ids=range(len(w))
    groups=[[i] for i in ids]
    if clusters:
        groups.extend(clusters)
    def values(a):
        return [z-x*v for z,x,v in zip(orig,a,w)]
    def good(a):
        v=values(a)
        return sum(v)>max([0]+[sum(v[i] for i in g) for g in groups])
    a=pack(w,k,[0]*len(w),high)
    if a is None or sum(values(a))<=0:
        return None
    if good(a):
        return a
    if not common:
        for g in groups:
            cost=[0 if i in g else w[i] for i in ids]
            b=pack(cost,k,[0]*len(w),high)
            if sum(v for i,v in enumerate(values(b)) if i not in g)<=0:
                return None
        return True
    if not equal:
        target=sum(orig)-k-1
        lo=[max(0,z-target) for z in orig]
        if clusters:
            for g in clusters:
                cap=sum(orig[i] for i in g)-target
                need=max(sum(lo[i] for i in g),cap)
                sub=pack([1]*len(g),need,[lo[i] for i in g],[high[i] for i in g])
                if sub is None:
                    return None
                for i,j in zip(g,sub):
                    lo[i]=j
        b=pack(w,k,lo,high)
        assert b is None or good(b)
        return b
    assert not clusters
    # Fix an upper bound on the largest single contribution, then maximize the sum.
    for t in sorted({0}|{z-j*v for z,v,h in zip(orig,w,high) for j in range(h+1) if z-j*v>0}):
        lo=[max(0,-((t-z)//v)) for z,v in zip(orig,w)]
        b=pack(w,k,lo,high)
        if b is not None and sum(values(b))>t:
            assert good(b)
            return b
    return None


def edge(U,equal,common,negative=False,clusters=None):
    V=[(n,m-d,m) for n,d,m in U] if negative else U
    M=sum(m for n,d,m in V)
    lo,hi=-1,M+1
    a=None
    while hi-lo>1:
        mid=(lo+hi)//2
        b=omission(V,mid,equal,common,clusters)
        if b is None:
            hi=mid
        else:
            lo,a=mid,b
    if negative and a is not None:
        return M-lo, [m-x for x,(_,d,m) in zip(a,U)] if common else True
    return (lo,a) if lo>=0 else (None,None)

def nested(U,groups,negative):
    # Equal sheet rates even when removing an entire gathering.
    V=[(n,m-d,m) for n,d,m in U] if negative else U
    M=sum(m for n,d,m in V)
    w,_=weights(V,True)
    def valid(a):
        x=[(d-j)*v for (_,d,m),v,j in zip(V,w,a)]
        return sum(x)>max([0]+x+[sum(x[i] for i in g) for g in groups])
    upper=edge(V,True,False,clusters=groups)[0]
    if upper is None:
        return None
    joint=edge(V,True,True)[0]
    # The common solution is also a solution for the sheet-only constraints.
    cap=min(upper,joint)
    # Add cheapest marks while all deletions retain sign, then check certificate.
    a=[0]*len(V)
    for i in sorted(range(len(w)),key=w.__getitem__):
        while a[i]<V[i][2]:
            a[i]+=1
            if not valid(a):
                a[i]-=1
                break
    assert valid(a) and sum(a)<=cap
    if negative:
        return dict(first_attained=M-sum(a),joint_lower=M-cap,adaptive=M-upper,allocation=[m-j for (_,d,m),j in zip(V,a)])
    return dict(last_attained=sum(a),joint_upper=cap,adaptive=upper,allocation=a)


def record(U):
    N,D,M=map(sum,zip(*U))
    out=dict(order='as listed',N=N,D=D,M=M,classification=dict(Counter(
        ('+' if d>0 else '')+('0' if 0<=d<=m else '')+('-' if d<m else '') for n,d,m in U)))
    z=ties(U)
    out['equal_zero_complete']=z is not None
    if z is None:
        # Limited constructive search confined to a small set of denominators.
        residual={44:-1,143:4,96:-3,99:-1,22:1,39:2,288:-5,16:-1,52:1}
        a=[d-residual.get(n,0) for n,d,m in U]
        assert all(0<=x<=m for x,(n,d,m) in zip(a,U))
        assert not sum(F(d-x,n) for x,(n,d,m) in zip(a,U))
        out['equal_zero_by_k']={sum(a):a}
    else:
        out['equal_zero_by_k']=z
    out['rates']={}
    for j in range(5):
        p=F(j,4)
        for k in sorted({int(p*M),-((-p*M)//1)}):
            a=envelope(U,k)
            b=envelope(U,k,p)
            assert b and a[0][0]<=b[0][0]<=b[1][0]<=a[1][0]
            out['rates'][f'{p}@{k}']=dict(pooled=F(D-k,N),free=a,rounded=b)
    w,L=weights(U,True)
    # Each additional mark has one fixed marginal cost.
    start=sum(d*v for (_,d,m),v in zip(U,w))
    costs=sorted(v for (n,d,m),v in zip(U,w) for _ in range(m))
    for label,seq in [('max',costs),('min',costs[::-1])]:
        val=start
        signs=Counter()
        for k,c in enumerate(seq+[0]):
            signs[(val>0)-(val<0)]+=1
            if val==0 and z is not None:
                assert k in z
            val-=c
        out[label+'_positive_zero_negative']=[signs[i] for i in [1,0,-1]]
    return out


def export(db):
    buf=io.StringIO()
    csvout=csv.writer(buf,lineterminator='\n')
    csvout.writerow('population group value rows N M D_absent D_present zero_k negative_first_k max_rate min_rate'.split())
    detail={}
    for p,t in db.items():
        for g,units in t.items():
            for k,z in units.items():
                n,d,m=unit(z)
                csvout.writerow([p,g,k,z[0],n,m,d,d-m,d if 0<=d<=m else 'NA',
                                 max(d+1,0) if d<m else 'NA',F(d,n),F(d-m,n)])
        for g in DIMS:
            units=t[g]
            U=list(map(unit,units.values()))
            r=record(U)
            r['order']=list(units)
            if g in ('sheet','gathering'):
                groups=[[j for j,k in enumerate(units) if k.partition('-')[0]==h] for h in t['gathering']]
                if g=='sheet':
                    r['nested_bound']=[nested(U,groups,neg) for neg in (False,True)]
                for eq,name in [(False,'pool'),(True,'mean'),(False,'both_levels_pool')]:
                    if name=='both_levels_pool' and g!='sheet':
                        continue
                    block=groups if name=='both_levels_pool' else None
                    for neg,tag in [(False,'last_plus'),(True,'first_minus')]:
                        r[name+'_'+tag]={mode:edge(U,eq,b,neg,block) for mode,b in [('joint',True),('adaptive',False)]}
            detail[p+'_'+g]=r
            print(p,g,r['classification'],'zero k',list(r['equal_zero_by_k']) if r['equal_zero_by_k'] is not None else '?',
                  *[(v['joint'][0],v['adaptive'][0]) for k,v in r.items() if k.endswith(('plus','minus'))])
    return {'direction.csv':buf.getvalue(),'envelopes.json':json.dumps(detail,default=str,indent=1)+'\n'}


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('debug checks required')
    for name,text in export(read()).items():
        target=ROOT/'editorial_audit'/name
        if sys.argv[1:]==['--save']:
            target.write_bytes(text.encode())
        else:
            assert target.read_text()==text
    print('aggregate checks passed')
