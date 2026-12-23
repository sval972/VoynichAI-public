"""Invented responses on abstract incidence only. See LIMITS.md."""
import sys,json,random,itertools,statistics
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parent))
from profile_design import Span,code,C,dot
from math import sqrt
D=Path(__file__).resolve().parents[1]/'reports/attribution'
def pattern(wide):
    b=(D/'algebra.json').read_bytes()
    assert sha256(b).hexdigest()==json.loads((D/'complete.json').read_bytes())['algebra']
    rows=[(h,h.split('-')[0],p) for h,p in json.loads(b)['adjustment']['sheet']['order']]
    assert len(rows)==45
    if wide:rows.extend((q+i,q,h+'B'+i) for q in 'xy' for i in 'BHPST' for h in '23')
    return rows
def avg(mask):
    return [F(i,sum(mask)) for i in mask] if any(mask) else None
def weights(rows):
    ps=[p for h,g,p in rows]
    u=sorted(set(ps))
    x=[code(p) for p in u]
    yes,w=Span(x,len(C['H23'])).certificate(C['H23'])
    additive=[w[u.index(p)]/ps.count(p) for p in ps] if yes else None
    sides=[avg([p[0]==a for p in ps]) for a in '23']
    pooled=None if None in sides else [a-b for a,b in zip(*sides)]
    paired=[]
    for h in sorted(set(v[0] for v in rows)):
        offers=[]
        for p in u:
            q='3'+p[1:]
            if p[0]!='2' or not all((h,z) in [(a,b) for a,_,b in rows] for z in [p,q]):continue
            offers.append([int(a==h)*((b==p)-(b==q)) for a,g,b in rows])
        if offers:paired.append([F(sum(v),len(v)) for v in zip(*offers)])
    local=[sum(v)/len(v) for v in zip(*paired)] if paired else None
    return dict(pool=pooled,span=additive,local=local)
def law(rows,e,v,m):
    y=[]
    units=[None]*len(rows) if not m else [r[m-1] for r in rows]
    groups=sorted(set(units)) if m else []
    for (h,g,p),a in zip(rows,units):
        i='BHPST'.index(p[2])
        offset=0
        if m:
            have={r[2][0] for r,z in zip(rows,units) if z==a}
            offset=6*(('2' in have)-('3' in have))
        y.append(50+{'1':2,'5':-2}.get(p[0],0)+4*(p[1]=='A')+
            [-6,0,6,3,-3][i]+(p[0]=='2')*(e+v*[-4,8,-4,0,0][i])+offset)
    return y,units,groups
def moments(w,y,us,gs):
    return dot(w,y),16*dot(w,w)+9*sum(sum(t for t,u in zip(w,us) if u==g)**2 for g in gs)
def check():
    rows=[('a','z','2BH'),('a','z','3BH'),('b','v','2BH')]
    for m in range(3):
        y,us,gs=law(rows,8,1,m)
        for w in weights(rows).values():
            mu,var=moments(w,y,us,gs)
            all_y=[]
            for signs in itertools.product([-1,1],repeat=len(gs)+len(y)):
                b=dict(zip(gs,signs))
                all_y.append(dot(w,[a+3*b.get(u,0)+4*t for a,u,t in zip(y,us,signs[len(gs):])]))
            assert statistics.mean(all_y)==mu and statistics.pvariance(all_y)==var
    assert all(x is None for x in weights(rows[:1]).values())
    assert weights([('a','a','2BH'),('b','b','3BS')])['span'] is None
    print('tiny exact moments and refusal checks passed')
def evaluate():
    out=[]
    for j,(wide,e,v,m) in enumerate(itertools.product(range(2),(0,8),range(2),range(3))):
        rows=pattern(wide)
        y,us,gs=law(rows,e,v,m)
        ws=weights(rows)
        assert (ws['local'] is not None)==bool(wide)
        errors={k:[] for k in ws}
        for i in range(64):
            rng=random.Random(244811000+100*j+i)
            offsets={g:rng.choice([-3,3]) for g in gs}
            values=[a+offsets.get(u,0)+rng.choice([-4,4]) for a,u in zip(y,us)]
            assert min(values)>=0 and max(values)<=100
            for k,w in ws.items():
                if w is not None:errors[k].append(dot(w,values)-e)
        for k,err in errors.items():
            rec=dict(wide=wide,common=e,varies=v,unit=m,method=k,n=len(err),refused=64-len(err))
            if err:
                mu,var=moments(ws[k],y,us,gs)
                rec.update(expected_error=str(mu-e),variance=str(var),bias=float(statistics.mean(err)),
                           sd=sqrt(statistics.pvariance(err)),within4=sum(abs(d)<=4 for d in err),
                           errors=list(map(str,err)))
            out.append(rec)
    with (D/'books.json').open('x') as f:json.dump(out,f,sort_keys=True)
    print('24 conditions, 1536 books saved')
if __name__=='__main__':
    assert __debug__
    check()
    if sys.argv[1:]==['evaluate']:evaluate()
