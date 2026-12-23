"""Fixed indicator models. All calculations have rational witnesses."""
from itertools import product,combinations
from fractions import Fraction as F
from functools import lru_cache
from collections import defaultdict,Counter
from profile_exact import Span,integer_rank,subtract,dot

FACTORS='HLI'
LEVELS=('1235','AB','BHPST')
DOMAIN=tuple(map(''.join,product(*LEVELS)))
TERMS={'add':(), 'HL':('HL',),'HI':('HI',),'LI':('LI',),
       'pairs':('HL','HI','LI'),'cells':('HLI',)}
def labels(levels=LEVELS):
    return tuple(f+a+b for f,v in zip(FACTORS,levels,strict=True) for a,b in combinations(v,2))
KEYS=labels()

def coordinate(p,f):
    return ''.join(p[FACTORS.index(k)] for k in f)
@lru_cache(None)
def cols(model='add'):
    return [(t,''.join(x)) for t in (tuple(FACTORS)+TERMS[model] if model!='cells' else TERMS[model])
            for x in product(*(LEVELS[FACTORS.index(k)] for k in t))]
@lru_cache(None)
def code(p,model='add'):
    assert p in DOMAIN
    return tuple(int(coordinate(p,t)==x) for t,x in cols(model))

def targets(key):
    f,a,b=key
    i=FACTORS.index(f)
    return [(p,p[:i]+b+p[i+1:]) for p in DOMAIN if p[i]==a]

def contrast(key):
    p,q=targets(key)[0]
    return tuple(subtract(code(p),code(q),1))
C={k:contrast(k) for k in KEYS}

def cert(space,c):
    yes,w=space.certificate(c)
    assert yes==(integer_rank([*space.x,c])==len(space.piv))
    return {'ok':yes,'weights' if yes else 'null':{j:str(z) for j,z in enumerate(w) if z}}

def design(ps):
    X=Span([code(p) for p in ps],len(cols()))
    return dict(order=list(ps),rank=len(X.piv),nullity=X.n-len(X.piv),tests={k:cert(X,c) for k,c in C.items()})

def compare(ps):
    out={}
    for model in TERMS:
        X=Span([code(p,model) for p in ps],len(cols(model)))
        tests={}
        for key in KEYS:
            t={}
            for a,b in targets(key):
                c=subtract(code(a,model),code(b,model),1)
                z=cert(X,c)
                if model=='add':assert C[key]==tuple(c)
                if a in ps and b in ps:assert z['ok']
                if model=='cells':assert z['ok']==(a in ps and b in ps)
                t[a+'-'+b]=z
            tests[key]=t
        out[model]=dict(rank=len(X.piv),columns=len(cols(model)),tests=tests)
    return out

def stock(rows,level):
    bank=defaultdict(set)
    for h,g,p in rows:bank[p].add(h if level=='sheet' else g)
    return dict(bank)
def edge_set(rows,key,kind):
    pairs=targets(key)
    left=stock(rows,'gathering' if kind=='gathering' else 'sheet')
    cross={h:g for h,g,p in rows}
    return {tuple(sorted((x,y))) for p,q in pairs for x in left.get(p,()) for y in left.get(q,())
            if x!=y and (kind!='separate' or cross[x]!=cross[y])}

def packing(E):
    # Exactly one vertex is pivoted. It is either unmatched or paired with one neighbor.
    E=frozenset(E)
    assert all(a<b for a,b in E)
    @lru_cache(None)
    def solve(edges):
        if not edges:return ()
        ns=Counter(v for e in edges for v in e)
        u=min(ns,key=lambda v:(ns[v],v))
        sub=frozenset(e for e in edges if u not in e)
        opts=[]
        for e in sorted(edges):
            if u in e:opts.append((e,)+solve(frozenset(f for f in sub if e[0] not in f and e[1] not in f)))
        if ns[u]>1:opts.append(solve(sub))
        return max(opts,key=len)
    sol=solve(E)
    ends=set(v for e in sol for v in e)
    assert set(sol)<=E and len(ends)==2*len(sol)
    # Independent upper certificate: delete B, other matches stay within components.
    V={v for e in E for v in e}
    for size in range(len(sol)+1):
        for B in combinations(sorted(ends),size):
            left=V-set(B)
            sizes=[]
            while left:
                comp={min(left)}
                while True:
                    new=comp|{x for e in E if comp.intersection(e) for x in e if x in left}
                    if new==comp:break
                    comp=new
                left-=comp
                sizes.append(len(comp))
            if len(sol)==size+sum(s//2 for s in sizes):
                return dict(maximum=len(sol),pairs=sol,barrier=B,components=sorted(sizes))
    raise ArithmeticError

def direct(rows,key):
    H,G=[stock(rows,z) for z in ('sheet','gathering')]
    offers={}
    for x,y in targets(key):
        if x in H and y in H:
            offers[x+'-'+y]=dict(sheets=[len(H[x]),len(H[y])],gatherings=[len(G[x]),len(G[y])],
                shared_sheet=sorted(H[x]&H[y]),shared_gathering=sorted(G[x]&G[y]))
    return dict(offers=offers,**{k:packing(edge_set(rows,key,k)) for k in ('sheet','gathering','separate')})

def powers(seq):
    for k in range(len(seq)+1):yield from combinations(seq,k)

def losing(bank,keys=KEYS):
    # Enumerate all unions of carriers, including simultaneous collateral losses.
    def survivors(D):
        return tuple(sorted(p for p,S in bank.items() if S-D))
    unions={frozenset().union(*(bank[p] for p in subset)) for subset in powers(sorted(bank))}
    failures={k:{s:[] for s in ('any','arm','alias')} for k in keys}
    @lru_cache(None)
    def checks(active):
        span=Span([code(p) for p in active],len(cols()))
        return {k:span.certificate(C[k])[0] for k in keys}
    for drop in sorted(unions,key=lambda z:(len(z),sorted(z))):
        active=survivors(drop)
        for k,ok in checks(active).items():
            if ok:continue
            f,a,b=k
            missing=not {a,b}<={p[FACTORS.index(f)] for p in active}
            for typ in ('any','arm' if missing else 'alias'):
                v=failures[k][typ]
                if not v or len(v[0])==len(drop):v.append(sorted(drop))
    # Independent search on maximal surviving profiles, by integer rank.
    # The largest retained unit set compatible with a profile subset excludes every other carrier.
    best={k:{s:None for s in ('any','arm','alias')} for k in keys}
    units=set.union(*bank.values())
    for sub in powers(sorted(bank)):
        removed={u for u in units if any(u in S and p not in sub for p,S in bank.items())}
        keep=[p for p in bank if not bank[p]<=removed]
        if set(keep)!=set(sub):continue
        A=[code(p) for p in keep]
        rank=integer_rank(A)
        for k in keys:
            if integer_rank([*A,C[k]])==rank:continue
            i=FACTORS.index(k[0])
            both=all(any(p[i]==v for p in keep) for v in k[1:])
            for typ in ('any','alias' if both else 'arm'):
                v=best[k][typ]
                if v is None or len(removed)<v[0]:best[k][typ]=(len(removed),{tuple(sorted(removed))})
                elif len(removed)==v[0]:v[1].add(tuple(sorted(removed)))
    for k in keys:
        for typ,v in failures[k].items():
            assert (None if not v else (len(v[0]),set(map(tuple,v))))==best[k][typ]
    return failures

def adjustment(rows,level):
    groups=defaultdict(set)
    for h,g,p in rows:groups[h if level=='sheet' else g].add(p)
    blocks=sorted(groups)
    ordered=[(u,p) for u in blocks for p in sorted(groups[u])]
    x=[code(p)+tuple(int(u==k) for k in blocks) for u,p in ordered]
    A=Span(x,len(cols())+len(blocks))
    diffs=[subtract(code(p),code(min(groups[u])),1) for u,p in ordered if p!=min(groups[u])]
    B=Span(diffs,len(cols()))
    assert len(A.piv)==len(B.piv)+len(blocks)
    ans={k:cert(A,c+(0,)*len(blocks)) for k,c in C.items()}
    for k,c in C.items():assert cert(B,c)['ok']==ans[k]['ok']
    return dict(order=ordered,blocks=blocks,rank=len(A.piv),within_rank=len(B.piv),tests=ans)
