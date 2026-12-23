"""Unordered location census only. No call matching a type's two locations."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dl_leaves import *
def variable(a,b):return len(set(a))>1 and len(set(b))>1 and not set(a).isdisjoint(b)
def limits(a,b):
    x=Counter(a);y=Counter(b);n=len(a);assert n==len(b)>0
    return sum(max(x[i]+y[i]-n,0) for i in x),sum(min(x[i],y[i]) for i in x),F(sum(x[i]*y[i] for i in x),n)
def category(a,b):
    if not set(a)&set(b):return 'disjoint'
    return ('mobile' if variable(a,b) else 'both fixed' if len(set(a))==len(set(b))==1 else 'recto fixed' if len(set(a))==1 else 'verso fixed')
def label(L,i,t):return tuple(L[i]['cell']),t
def index(L,X,face0):
    pages0={face(i,face0):i for i in L};V=defaultdict(lambda:defaultdict(list))
    for a,(_,U) in X.items():
        i=pages0.get(a.split('.')[0])
        if i:
            for j,t in U.items():V[label(L,i,t)][i].append((a,j))
    return {z:next(iter(v.values())) for z,v in V.items() if len(v)==1}
def location(V):return int(V[0][0].split('.')[0][1:-1])
def cell(z):return z[0],shape(z[1])
def independent(L,X,side):
    m={face(i,side):i for i in L};all0=defaultdict(set)
    for a,(_,T) in X.items():
        p=a.split('.')[0]
        if p in m:all0[m[p]].update(T.values())
    occ=Counter(label(L,i,v) for i,T in all0.items() for v in T)
    return {(tuple(L[i]['cell']),v):i for i,T in all0.items() for v in T if occ[label(L,i,v)]==1}
def census(L,X):
    V=[index(L,X,s0) for s0 in 'rv']
    U=sorted(V[0].keys()&V[1].keys())
    J=group(U,cell)
    m=[[sorted(location(T[z]) for z in items) for T in V] for items in J.values()]
    # Redo with occurrence sets per side and no shared ordering of types between sides.
    for h,T in zip('rv',V):
        assert independent(L,X,h)=={z:location(v) for z,v in T.items()}
    return [dict(q=k[0][0],a=a,b=b,kind=category(a,b)) for k,(a,b) in zip(J,m,strict=True)]
def count(L,C):
    M=[u for u in C if u['kind']=='mobile']
    H={L[i]['h'] for u in M for k in ('a','b') for i in u[k]}
    n=lambda A:sum(len(v['a']) for v in A)
    bounds=[limits(v['a'],v['b']) for v in M]
    assert all((limits(u['a'],u['b'])[0]<limits(u['a'],u['b'])[1])==(u['kind']=='mobile') for u in C)
    summary=[n(C),len(C),len(M),n(M),len(H),len(set(map(q,H))),max(len(v['a']) for v in M),
        str(sum(x[2] for x in bounds)),sum(x[1] for x in bounds),sum(v['q']=='q20' for v in M)]
    return dict(cells=C,summary=summary)
def testC():
    for n in range(1,5):
        V=list(itertools.combinations_with_replacement(range(4),n))
        for a,b in itertools.product(V,repeat=2):
            r=[sum(i==j for i,j in zip(a,c)) for c in itertools.permutations(b)]
            assert variable(a,b)==(len(set(r))>1)
            assert limits(a,b)==(min(r),max(r),avg(r))
if __name__=='__main__':
    safe();testC()
    if sys.argv[1]=='count':
        guard('leafscope','masks');begin('countC')
        L,I=data();R,X=project()
        Y={w:count(L,census(L,X[w])) for w in W}
        print([Y[w]['summary'] for w in W])
        save('margins',Y)
        assert [Y[w]['summary'] for w in W]==[[394,311,22,63,18,5,4,'151/12',28,16],[333,268,18,53,16,4,4,'11',24,12]]
    else:assert sys.argv[1]=='test'
