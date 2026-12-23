"""Post-closure certificate check. Pure integer ranks and finite set packing."""
from pathlib import Path
from itertools import product,combinations
import json,hashlib,sys
from fractions import Fraction as F
from functools import lru_cache

ROOT=Path(__file__).resolve().parents[1]/'reports/attribution'
PIN='3bbd5f124bb3352362e4b3306d0eeb8dd821c2c7f5b5665ecf9b66c78644d46e'
TRIPLE=('IHP','IHT','IPT')
def verify():
    def get(name,h):
        p=ROOT/(name+'.json')
        assert p.resolve()==p
        b=p.read_bytes()
        assert hashlib.sha256(b).hexdigest()==h
        return json.loads(b)
    receipt=get('complete',PIN)
    assert set(receipt)=={'all','train','validation','algebra','admission','loss'}
    return {k:get(k,v) for k,v in receipt.items()}

def subsets(xs):
    a=sorted(xs)
    for n in range(len(a)+1):
        for p in combinations(a,n):yield frozenset(p)
def order(t):return len(t),sorted(t)
def minimal(family):
    out=[]
    for s in sorted(set(family),key=order):
        if not any(t<=s for t in out):out.append(s)
    return out
def names(s):return [sorted(t) for t in s]
LEVELS=[(i,v) for i,a in enumerate(('1235','AB','BHPST')) for v in a]
def row(p):return [int(p[i]==a) for i,a in LEVELS]
def contrast(k):return [int(i=='HLI'.index(k[0]))*((a==k[1])-(a==k[2])) for i,a in LEVELS]
def rank(rows):
    pivots={}
    for x in rows:
        for i in range(len(x)):
            if not x[i]:continue
            if i not in pivots:
                pivots[i]=x
                break
            y=pivots[i]
            x=[u*y[i]-v*x[i] for u,v in zip(x,y)]
    return len(pivots)
@lru_cache(None)
def kernels(ps,keys):
    by={k:[] for k in keys+('joint',)}
    for s in subsets(ps):
        X=[row(p) for p in s]
        r=rank(X)
        ok={k for k in keys if rank(X+[contrast(k)])==r}
        for k in ok:by[k].append(s)
        if set(TRIPLE)<=ok:by['joint'].append(s)
    return {k:minimal(v) for k,v in by.items()}

def sparse(v,ps):
    return {p:str(t) for p,t in zip(ps,v) if t}
def witnesses(t):
    # Independent derivation from one archived solution and full relation basis.
    ps=t['order']
    assert len(t['identities'])==len(ps)-rank([row(p) for p in ps])<=1
    def vector(d):return [F(d.get(str(i),'0')) for i in range(len(ps))]
    r=vector(t['identities'][0] if t['identities'] else {})
    assert any(r)==bool(t['identities'])
    ans={}
    for k in TRIPLE:
        cert=t['tests'][k]
        ans[k]=[]
        if not cert['ok']:continue
        v=vector(cert['weights'])
        for z in sorted({-x/y for x,y in zip(v,r) if y} or {F(0)}):
            w=[x+z*y for x,y in zip(v,r)]
            assert [sum(a*b for a,b in zip(w,col)) for col in zip(*(row(p) for p in ps))]==contrast(k)
            ans[k].append(sparse(w,ps))
    return ans

def carriers(t,u):
    c=t['initial']['counts']
    used={}
    for h,z in t['deletions'][u].items():
        assert set(z['counts'])<=set(c)
        used[h]={p:n-z['counts'].get(p,0) for p,n in c.items() if n>z['counts'].get(p,0)}
        assert used[h]
    assert all(sum(g.get(p,0) for g in used.values())==n for p,n in c.items())
    return used

def supports(kernels,units):
    # A unit selected for several required profiles within a sample consumes one slot.
    by={p:[u for u,x in units.items() if p in x] for p in set().union(*kernels)}
    return minimal(frozenset(comb) for needed in kernels for comb in product(*(by[p] for p in sorted(needed))))

def pack(family,upper):
    # Partition by one mandatory hit, then search disjoint choices within that bound.
    if not family:return []
    assert all(a&upper for a in family)
    cells={u:[] for u in sorted(upper)}
    for s in family:cells[min(s&upper)].append(s)
    groups=sorted(cells.values(),key=len)
    best=[]
    def walk(i,taken,sol):
        nonlocal best
        if len(sol)>len(best):best=sol
        if len(sol)+len(groups)-i<=len(best):return
        for s in groups[i]:
            if not taken&s:walk(i+1,taken|s,sol+[s])
            if len(best)==len(groups):return
        walk(i+1,taken,sol)
    walk(0,set(),[])
    return best

def bound(ks,units):
    # Remove carrier unions for profiles that meet every minimal witness.
    if not ks:return frozenset()
    ps=set.union(*(set(t) for t in ks))
    return min((frozenset(u for u,x in units.items() if any(p in x for p in cut))
               for cut in subsets(ps) if all(s&cut for s in ks)),key=order)
def proof(k,ks,units,kind):
    if kind=='direct':
        ks=[s for s in ks if len({p[:2] for p in s})==1]
    upper=bound(ks,units)
    pools=supports(ks,units)
    sol=pack(pools,upper)
    assert len(set().union(*sol))==sum(map(len,sol))
    # Two-sided certificate: direct substitution on each proposed sample, plus failure on complement of cut.
    def ok(U):
        ps={p for h in U for p in units[h]}
        if kind=='direct':
            return any(all(w+i in ps for i in ('HPT' if k=='joint' else k[1:])) for w in {p[:2] for p in ps})
        x=[row(p) for p in ps]
        return rank(x)==rank(x+[contrast(a) for a in (TRIPLE if k=='joint' else [k])])
    assert all(ok(s) for s in sol) and not ok(set(units)-upper)
    assert len(sol)==len(upper) # equality must be demonstrated for this ledger, never assumed
    return dict(maximum=len(sol),packing=names(sol),cut=sorted(upper),minimal_unit_sets=len(pools))

def audit():
    src=verify()
    out={}
    for label in ('all','train','validation'):
        z=src[label]
        t=z['initial']
        keys=tuple(sorted(t['tests']))
        ks=kernels(tuple(t['order']),keys)
        eq=witnesses(t)
        assert all(ks[k]==minimal(map(frozenset,eq[k])) for k in TRIPLE)
        assert ks['joint']==minimal(frozenset().union(*g) for g in product(*(ks[k] for k in TRIPLE)))
        a=out[label]=dict(minimal={k:names(ks[k]) for k in TRIPLE+('joint',)},weights=eq)
        stocks={u:carriers(z,u) for u in ('sheet','gathering')}
        for unit,units in stocks.items():
            if label=='all':
                assert sorted((u,p) for u in units for p in units[u])==list(map(tuple,src['algebra']['adjustment'][unit]['order']))
            for u in units:
                for p,n in units[u].items():
                    if unit=='sheet':assert p in stocks['gathering'][u.split('-')[0]]
            a[unit]={}
            for k in keys+('joint',):
                rec=dict(add=proof(k,ks[k],units,'add'))
                if k in TRIPLE+('joint',):rec['direct']=proof(k,ks[k],units,'direct')
                if k!='joint':
                    cut=rec['add']['cut']
                    if label=='all':assert cut in src['loss'][unit][k]['any']
                    if len(cut)==1:assert cut[0] in z['failures'][k][unit]
                    assert bool(cut)==t['tests'][k]['ok']
                a[unit][k]=rec
    return out
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.flags.no_site
    data=json.dumps(audit(),sort_keys=True,indent=1)+'\n'
    path=ROOT/'disjoint.json'
    if sys.argv[1:]==['save']:
        with path.open('x',newline='\n') as f:f.write(data)
    else:
        assert len(sys.argv)==1 and path.read_text()==data
    print('All saved-certificate packing bounds meet, for all three scopes')
