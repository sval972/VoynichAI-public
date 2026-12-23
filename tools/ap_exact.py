"""Tighten the same aggregate LP intervals with exact sparse rational pivots."""
import sys
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ap_frame as f,ap_verify as a,ap_certify as audit
def solve(parts):
    m=len(parts[0][0]);n=len(parts);l=n+m
    rows=[];rhs=2*l
    for j,(e,g,i) in enumerate(parts):
        rows.append({k:x-y for k,(x,y) in enumerate(zip(e,i)) if x!=y}|{m+j:F(-1),l+j:F(1)})
    for k in range(m):rows.append({k:F(1),l+n+k:F(1),rhs:F(1)})
    c=[sum(i[k]-g[k] for e,g,i in parts) for k in range(m)]
    z={k:x for k,x in enumerate(c) if x}|{m+j:F(1) for j in range(n)}
    basis=list(range(l,2*l))
    for _ in range(20000):
        j=min((k for k,x in z.items() if k!=rhs and x<0),default=None)
        if j is None:break
        _,_,idx=min((r.get(rhs,0)/r[j],basis[i],i) for i,r in enumerate(rows) if r.get(j,0)>0)
        pivot=rows[idx];v=pivot[j]
        for k in pivot:pivot[k]/=v
        for r in [*rows,z]:
            if j in r and r is not pivot:
                x=r[j]
                for k,y in pivot.items():
                    t=r.get(k,0)-x*y
                    if t:r[k]=t
                    else:r.pop(k,None)
        basis[idx]=j
    else:raise RuntimeError
    X={b:r.get(rhs,0) for b,r in zip(basis,rows)}
    u=z.get(rhs,0)
    rec=dict(score=[str(X.get(j,0)) for j in range(m)],mix=[str(z.get(l+j,0)) for j in range(n)],
             lo=str(u),hi=str(u),tight=True)
    audit.certificate(parts,rec)
    return rec
def test():
    assert solve([[[F(int(x),10) for x in t] for t in ['523','226','253']]])['lo']=='3/10'
    assert solve([[[F(a,2),F(1-a,2)] for a in u] for u in [(1,1,0),(0,1,1)]])['hi']=='0'
def run(w):
    f.check('lock');f.check('split_fix');assert f.get('independent')['A']
    S,V=a.rows(f.read(False)[w],None,False)
    previous=f.get('geometry')[w]['regions']
    results={}
    for key,old in previous.items():
        H=sorted(h for h in S if key not in [h,f.q(h)])
        vals={}
        for name,units in [('sheet',[S[h] for h in H]),('cell',[V[j] for j in sorted(V) if j[0] in H])]:
            new=solve([[[x/len(H) for x in r] for r in T] for T in units])
            assert F(old[name]['lo'])<=F(new['lo'])<=F(old[name]['hi'])
            vals[name]=new
        assert F(vals['cell']['lo'])<=F(vals['sheet']['lo'])<=F(old['fixed']['distance'])
        results[key]=vals
    f.put('exact_'+w,results)
    print(w,[float(F(t['lo'])) for t in results['all'].values()],flush=True)
if __name__=='__main__':
    f.safe();test()
    if len(sys.argv)==2 and sys.argv[1] in f.W:run(sys.argv[1])
    else:assert sys.argv[1:]==['test']
