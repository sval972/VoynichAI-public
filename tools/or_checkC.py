"""Rational verification, explicit residuals and independent whole-run moves."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from or_coherent import *
import or_C as C
@lru_cache(None)
def residual(x,mode):
    if mode:
        A=Counter(zip(*(x[j:] for j in range(mode))))
        return {''.join(t):F(k,sum(A.values())) for t,k in A.items()}
    out=defaultdict(F);centers=group(range(1,len(x)-1),x.__getitem__)
    for y,I in centers.items():
        for i in I:
            out[x[i-1:i+2]]+=F(1,len(x)-2)
            for j in I:out[x[i-1]+y+x[j+1]]-=F(1,len(I)*(len(x)-2))
    B=defaultdict(F);D0=defaultdict(F)
    for t,r in out.items():B[t[:2]]+=r;D0[t[1:]]+=r
    assert not any(B.values()) and not any(D0.values())
    return {t:v for t,v in out.items() if v}
@lru_cache(None)
def dot(a,b,m):
    x=residual(a,m);y=residual(b,m)
    return sum((x[t]*y[t] for t in x.keys()&y.keys()),F())
def vote(a,b,c,d,m=0):
    V=dot(a,b,m)-dot(a,c,m)-dot(d,b,m)+dot(d,c,m)
    return 1+(V>0)-(V<0)
def audit(M,Z):
    import or_scope
    for w,R in M.items():
        z=Z[w];X=z['cores'];J=z['windows'];U=z['runs']
        assert set(J)==set(or_scope.verify(R,'C')) and len(J)==len(set(J))
        assert sorted(J,key=order)==J and {t for a in J for t in window(a)}==set(X)
        for a,x in X.items():
            assert len(x)==sum(R[a]['L'])-8>=16
            v,d=C.vector(x,0)
            assert {t:F(n,d) for t,n in v.items()}==residual(x,0)
        for run in U:
            assert run==[step(run[0],j) for j in range(len(run))]
            assert all(R[a]['z']=='inside' for a in run[:-1])
            assert not any(step(run[0],-1)==a or step(run[-1],-2)==a for a in J)
        assert [a for run in U for a in run[:-3]]==J
        H=[R[a]['h'] for a in J];T=Counter(H)
        verify('C',H,z,199)
        for k,a in enumerate(J):
            y=[X[t] for t in window(a)]
            assert F(vote(*y),2)==F(z['scores'][k])
            assert [vote(*y,m) for m in (3,2)]==z['raw'][k]
        r=sd('C',-1,w,'real','disrupt')
        for b,ref in enumerate(z['draws']):
            V=dict(X);perm=0
            for run in U:
                y=run[1:-1];L=y.copy();r.shuffle(L)
                for i,j in zip(y,L):
                    V[i]=X[j];perm+=i!=j
            assert perm==z['reloc'][b] and sum(X[k]!=v for k,v in V.items())==z['movement'][b]
            agg=Counter()
            for a,h in zip(J,H):agg[h]+=vote(*(V[t] for t in window(a)))
            assert avg([F(agg[h],2*T[h]) for h in T])==F(ref)
    def local(a,I,v):return F(vote(*(Z[W[j]]['cores'][t] for t,j in zip(window(a),v))),2)
    check_range(M,'C',Z['range'],local)
def fixture():
    C.fixtures()
    for x in itertools.product('ab',repeat=8):
        t=''.join(x)
        v,d=C.vector(t,0)
        assert {k:F(i,d) for k,i in v.items()}==residual(t,0)
    for x in itertools.product(C.cores+['abbaaba','a'*16],repeat=4):
        for m in [0,3,2]:assert vote(*x,m)==C.credit(*x,m)
if __name__=='__main__':
    safe();fixture()
    if sys.argv[1]=='audit':
        guard('scope','intake','lockC','preC')
        audit(read('roster'),read('outC'));decision('C');save('auditC',{'ok':True})
    else:assert sys.argv[1]=='test'
