"""After-drawing profile. Exact integer fold weights, exact inclusive comparisons."""
import sys,math,random,hashlib
from collections import defaultdict,Counter
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ap_frame as f
ROLES=(0,1,2)
def weights(c):
    H=Counter()
    for k,t in c.items():H[k[0]]+=f.cap(t)
    return {k:F(f.cap(t),H[k[0]]) for k,t in c.items()}
def seed(*x):return int.from_bytes(hashlib.sha256(repr(('E2430',*x)).encode()).digest(),'big')
def sample(R,case):
    if case is None:return [[f.ABC.index(a) for a in r['A']] for r in R]
    condition,rep=case
    A=[]
    for r in R:
        z=random.Random(seed(*case,'sheet',r['h'])).randrange(4)
        row=[]
        for j,l in enumerate(r['L']):
            role=0 if j==0 else 2 if j!=f.gi(r) else [0,2,1,0 if l%2 else 2,3][condition]
            p=list(((48,12,8,12),(30,30,8,12),(12,48,8,12),(8,8,52,12))[role])
            p[z]+=20
            u=random.Random(seed(*case,'site',f.key(r),j)).randrange(100)
            row.append(sum(u>=sum(p[:k]) for k in range(1,4)))
        A.append(row)
    return A
def vectors(c,A,m):
    w=weights(c)
    D=math.lcm(*( (w[k]/len(ids)).denominator for k,t in c.items() for ids in t))
    B={}
    for k,t in c.items():
        M=B.setdefault(k[0],[[0]*m for _ in ROLES])
        for r,ids in enumerate(t):
            n=w[k]*D/len(ids)
            assert n.denominator==1
            for i,j in ids:M[r][A[i][j]]+=int(n)
    assert all(sum(v)==D for M in B.values() for v in M)
    return B,D
def dif(x,y):return [a-b for a,b in zip(x,y)]
def dot(x,y):return sum(a*b for a,b in zip(x,y))
def score(T):
    a=dif(T[0],T[2]);b=dif(T[1],T[2])
    N=dot(a,a) or 1
    t=max(0,min(N,dot(a,b)))
    v=[N*y-t*x for x,y in zip(a,b)]
    L=min(v);span=max(v)-L
    if not span:return [1]*len(a),2
    s=[x-L for x in v]
    assert dot(b,s)>0 and dot(dif(b,a),s)>0
    return s,span
def grouping(B):
    G={}
    for h,T in B.items():
        b=f.q(h)
        if b not in G:G[b]=T
        else:G[b]=[list(map(sum,zip(x,y))) for x,y in zip(G[b],T)]
    assert len(G)>1
    return G
def total(G):return [[sum(a) for a in zip(*t)] for t in zip(*G.values())]
def subtract(X,Y):return [dif(x,y) for x,y in zip(X,Y)]
def held(B,D):
    G=grouping(B);T=total(G)
    S={q:score(subtract(T,Y)) for q,Y in G.items()}
    vals=[sum(F(dot(s,t[r]),d*D*len(B)) for q,t in G.items() for s,d in [S[q]]) for r in ROLES]
    return vals,S
def gaps(x):return [x[1]-x[r] for r in (0,2)]
def swap(G,r,k):
    out=[]
    for b,t in enumerate(G):
        v=list(t)
        if k>>b&1:v[1],v[r]=v[r],v[1]
        out.append(v)
    return out
def disruption(B,D,r,base):
    G=list(grouping(B).values());K=D*len(B)
    out=[];sign=[]
    # integer cross products sum the held contributions with exact ordering
    for k in range(1<<len(G)):
        M=swap(G,r,k);T=total(dict(enumerate(M)))
        n=0;d=1
        for t in M:
            v,l=score(subtract(T,t))
            n=n*l+d*dot(dif(t[1],t[r]),v);d*=l
        z=n*base.denominator-d*K*base.numerator
        sign.append((z>0)-(z<0));out.append(n/(d*K))
    assert sign[0]==0
    return dict(values=out,cmp=sign,inclusive=sum(s>=0 for s in sign),ties=sign.count(0),
                complement_equal=all(a==b for a,b in zip(out,reversed(out))))
def omissions(B):
    for u in [*sorted(B),*sorted(grouping(B))]:
        yield u,{h:t for h,t in B.items() if u not in (h,f.q(h))}
def run(R,case=None,side=False):
    c=f.cells(R,side);A=sample(R,case);m=25 if case is None else 5
    B,D=vectors(c,A,m)
    val,S=held(B,D);g=gaps(val)
    omit={u:gaps(held(T,D)[0]) for u,T in omissions(B)}
    tail=[disruption(B,D,r,d) for r,d in zip((0,2),g)]
    gates=[min(g)>=F(1,20),min(map(min,omit.values()))>0,all(20*t['inclusive']<=len(t['cmp']) for t in tail)]
    adv=F();wt=weights(c)
    for k,t in c.items():
        s,d=S[f.q(k[0])]
        x=[F(sum(s[A[i][j]] for i,j in ids),d*len(ids)) for ids in t]
        adv+=wt[k]*min(gaps(x))/len(B)
    return dict(val=list(map(float,val)),gaps=list(map(float,g)),exact=list(map(str,g)),gates=gates,call=all(gates),cell=float(adv),
                fold={q:[v,d] for q,(v,d) in S.items()},sheets=list(B),blocks=list(S),
                omit={u:list(map(float,p)) for u,p in omit.items()},swap=tail)
def run_batch(cond):
    f.check('lock')
    B=f.get('masked')
    for rep in range(40):
        name='c%d_%02d'%(cond,rep)
        if (f.D/(name+'.json')).exists():
            assert f.get(name)['case']==[cond,rep]
            continue
        f.put(name,dict(case=[cond,rep],views={w:run(R,(cond,rep)) for w,R in B.items()}))
        if rep%10==9:print(cond,rep,flush=True)
def native():
    f.check('lock');f.check('cal_lock')
    assert f.get('calibration')['audit']
    (f.D/'measure.start').touch(exist_ok=False)
    B=f.read(False)
    assert {w:[{k:v for k,v in r.items() if k!='A'} for r in R] for w,R in B.items()}==f.get('masked')
    f.put('measurement',{w:{name:run(R,None,side) for name,side in [('main',False),('side',True)]} for w,R in B.items()})
if __name__=='__main__':
    f.safe()
    if sys.argv[1:]==['measure']:native()
    elif len(sys.argv)==3 and sys.argv[1]=='batch' and sys.argv[2] in list('01234'):run_batch(int(sys.argv[2]))
    else:raise ValueError
