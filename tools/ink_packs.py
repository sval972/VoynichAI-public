import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ink_stock import *
from mo_capacity import packing

def graph(T,unit):
    R,S=T['lines'],T['sites']
    def key(v):
        z=S[v]['line']
        return v if unit=='site' else z if unit=='line' else R[z][unit]
    return {k:(*sorted([key(a),key(b)]),S[a]['type']) for k,(a,b) in T['pairs'].items()}

def solve(U,rainbow):
    # Prove an unrestricted endpoint bound. Try a distinct string on each matched edge.
    G=defaultdict(list)
    for k,(a,b,c) in U.items():
        assert a!=b
        G[a,b].append(k)
    m=packing(sorted(G));M=[G[tuple(sorted(e))] for e in m['matching']]
    cert={'barrier':m['removed'],'limit':len(M)}
    if not rainbow:return [v[0] for v in M],cert
    picked={};bad=[]
    def augment(i,seen):
        for k in M[i]:
            c=U[k][2]
            if c in seen:continue
            seen.add(c)
            if c not in picked or augment(picked[c][0],seen):
                picked[c]=(i,k);return True
        return False
    for i in range(len(M)):
        if not augment(i,set()):bad.append(i)
    best=sorted(k for _,k in picked.values())
    if not bad:return best,cert
    if len(best)==len({r[2] for r in U.values()}):return best,{'colors':len(best)}
    # Every distinct-string solution uses no edge or exactly one edge of color c.
    colors=Counter(t[2] for t in U.values())
    c=min((U[k][2] for i in bad for k in M[i]),key=colors.get)
    V={k:e for k,e in U.items() if e[2]!=c};parts={}
    for p in [k for k in U if U[k][2]==c]+['none']:
        endpoints=set() if p=='none' else set(U[p][:2])
        X={k:r for k,r in V.items() if endpoints.isdisjoint(r[:2])}
        L,part=solve(X,True)
        if p!='none':L.append(p)
        if len(L)>len(best):best=L
        if len(best)==len(M):return best,cert
        parts[p]=part
    return best,dict(branch=c,children=parts)

def upper(U,C):
    if 'colors' in C:
        n=len({e[2] for e in U.values()});assert n==C['colors'];return n
    if 'branch' in C:
        c=C['branch'];Y=C['children']
        assert set(Y)=={'none'}|{p for p,e in U.items() if e[2]==c}
        return max(int(p!='none')+upper({k:e for k,e in U.items() if e[2]!=c and
            (p=='none' or not set(e[:2])&set(U[p][:2]))},y) for p,y in Y.items())
    V=set(t for a,b,c in U.values() for t in [a,b]);A=set(C['barrier']);assert A<=V
    adj=defaultdict(set)
    for a,b,c in U.values():adj[a].add(b);adj[b].add(a)
    left=V-A;odd=0
    while left:
        stack=[left.pop()];n=0
        while stack:
            v=stack.pop();n+=1
            new=adj[v]&left;left-=new;stack.extend(new)
        odd+=n%2
    h=(len(V)+len(A)-odd)//2
    assert h==C['limit']
    return h
def verify(U,z,rainbow):
    L,C=z
    assert len({v for k in L for v in U[k][:2]})==2*len(L)
    if rainbow:assert len({U[k][2] for k in L})==len(L)
    else:assert 'barrier' in C
    assert upper(U,C)==len(L)
def fixture():
    import random
    r=random.Random(22321)
    for i in range(160):
        U={str(j):(*sorted(r.sample(range(7),2)),r.randrange(4)) for j in range(i%10)}
        for flag in [False,True]:
            a=solve(U,flag);verify(U,a,flag)
            assert len(a[0])==max(len(v) for j in range(4) for v in itertools.combinations(U.values(),j)
              if len({x for t in v for x in t[:2]})==2*j and (not flag or len({t[2] for t in v})==j))
def cases(T):
    for k in ('site','line','sheet','gathering'):
        E=graph(T,k)
        if k!='gathering':yield k,E
        else:yield 'gathering-distinct',{p:t for p,t in E.items() if t[0]!=t[1]}
    E=graph(T,'sheet')
    V=sorted({t for v in E.values() for t in v[:2]})
    for x in sorted({i.split('-')[0] for i in V}):
        yield 'omit '+x,{p:t for p,t in E.items() if all(i.split('-')[0]!=x for i in t[:2])}
    for j in (1,2):
        for M in itertools.combinations(V,j):yield 'drop '+' '.join(M),{p:t for p,t in E.items() if set(M).isdisjoint(t[:2])}
def run(write):
    T=get('ledger');assert build()==T
    Y={};summary=defaultdict(Counter)
    for i,(name,U) in enumerate(cases(T)):
        k='cert%02d'%(i//50)
        if not i%50:
            pending=not (D/(k+'.json')).exists()
            assert write or not pending
            block={} if pending else get(k)
        if pending:block[name]=[solve(U,v) for v in ([False] if name in ('site','line') else [False,True])]
        for j,r in enumerate(block[name]):verify(U,r,j)
        L=[len(r[0]) for r in block[name]]
        # Expected 16 contradicted by an explicit 20-edge witness. Check both optima.
        if name=='sheet':assert L==[20,20]
        Y[name]=[len(U),*L]
        kind='drop'+str(len(name.split())-1) if name.startswith('drop') else name.split()[0]
        summary[kind][tuple(L)]+=1
        if i%50==49:
            if pending:save(k,block)
            print(i+1,flush=True)
    assert len(Y)==966
    if pending:save(k,block)
    if write:save('packing',Y)
    assert Y==get('packing')
    print(dict(summary))
if __name__=='__main__':
    safe();fixture()
    if sys.argv[1:] in (['write'],['verify']):run(sys.argv[1]=='write')
    else:assert sys.argv[1:]==['test']
