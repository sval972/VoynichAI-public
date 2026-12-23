"""Exact finite-memory envelope for overlapping four-row functions."""
from or_engine import *
bits=list(itertools.product(range(2),repeat=4))
def segments(A):
    # Keep the missing positions even when a window's contribution is zero.
    for p,T in group(A,lambda a:order(a)[0]).items():
        lo=min(order(x)[1] for x in T);hi=max(order(x)[1] for x in T)
        yield p,[addr(p,n) for n in range(lo,hi+4)]
def optimum(tables,fn):
    best=F(0);assignment={}
    for p,run in segments(tables):
        D0={():F(0)};parents=[]
        for j,a in enumerate(run):
            P={};C={}
            for old,v in D0.items():
                for b in (0,1):
                    seq=old+(b,);z=seq[-3:]
                    gain=tables[run[j-3]][seq] if j>=3 and run[j-3] in tables else 0
                    if z not in P or fn(P[z],v+gain)!=P[z]:
                        P[z]=v+gain;C[z]=old
            parents.append(C);D0=P
        last=fn(D0,key=D0.get);best+=D0[last]
        for j in reversed(range(len(run))):
            assignment[run[j]]=last[-1];last=parents[j][last]
    return best,{a:assignment[a] for t in tables for a in window(t)}
def envelope(M,k,score):
    U=joint(M,k);H=[M['IT'][a]['h'] for a in U]
    w,d=weights(H);tables={};vals={}
    for a,c in zip(U,w):
        assert all(M['IT'][t]['h']==M['ZL'][t]['h']==M['IT'][a]['h'] for t in window(a))
        vals[a]=[score(a,U[a],v) for v in bits]
        tables[a]={v:r*c/d for v,r in zip(bits,vals[a])}
    out=dict(n=len(U),sheet=len(set(H)),gathering=len(set(map(q,H))),
             table={a:list(map(str,V)) for a,V in vals.items()},
             fixed=[str(sum(t[b] for t in tables.values())) for b in (bits[0],bits[-1])],
             independent=[str(sum(fn(v.values()) for v in tables.values())) for fn in (min,max)])
    for k,fn in [('lo',min),('hi',max)]:
        x,selected=optimum(tables,fn);out[k]=[str(x),selected]
    return out
def reverse(T,fn):
    # Backward value functions, with no forward backpointers.
    answer=0
    for p,A in group(T,lambda a:order(a)[0]).items():
        V={b[1:]:0 for b in bits}
        for n in reversed(range(min(order(a)[1] for a in A),1+max(order(a)[1] for a in A))):
            a=addr(p,n)
            V={y:fn(V[(*y[1:],t)]+(T[a][(*y,t)] if a in T else 0) for t in (0,1)) for y in V}
        answer+=fn(V.values())
    return answer
def check_range(M,k,Z,alt):
    U=joint(M,k);h={a:M['ZL'][a]['h'] for a in U};C=Counter(h.values())
    T={}
    for a,I in U.items():
        Y={v:alt(a,I,v) for v in bits}
        assert list(Y.values())==list(map(F,Z['table'][a]))
        T[a]={v:x/(len(C)*C[h[a]]) for v,x in Y.items()}
    for name,fn in [('lo',min),('hi',max)]:
        b,V=Z[name]
        assert F(b)==reverse(T,fn)==sum(T[a][tuple(V[t] for t in window(a))] for a in U)
def fixture_dp():
    A={addr('p',j):{v:int(v==tuple(map(int,s))) for v in bits} for j,s in enumerate(['0001','1110','1000'])}
    vals=[sum(A[addr('p',j)][u[j:j+4]] for j in range(3)) for u in itertools.product([0,1],repeat=6)]
    assert Counter(vals)=={0:52,1:12}
    for j in range(8):
        P={a:{v:F(z*3-1,7) for v,z in t.items()} for i,(a,t) in enumerate(A.items()) if j>>i&1}
        for fn in (min,max):
            x=fn(sum(t[u[order(a)[1]:order(a)[1]+4]] for a,t in P.items()) for u in itertools.product([0,1],repeat=6))
            assert x==optimum(P,fn)[0]==reverse(P,fn)
def keys(R,J,common):
    K=set(disjoint(J,4))
    for a in J:
        rows=[R[t] for t in window(a)]
        H=rows[0]
        yield ['all',H['label'],'body' if all(not r['opening'] and not r['end'] for r in rows) else 'edge',
               'strict' if all(r['strict'] for r in rows) else 'spacing','disjoint' if a in K else 'overlapping',
               'shared address' if a in common else 'other address']
def signs(V,t=0):return [sum(v>t for v in V),sum(v==t for v in V),sum(v<t for v in V)]
def describe(k,H,U,V,K):
    z=breakdown(H,V,K)
    return {key0:[*t,*signs([x for x,keys0 in zip(U,K) if key0 in keys0],F(1,2) if k=='C' else 0)] for key0,t in z.items()}
