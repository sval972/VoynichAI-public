"""Exact proofs and independent examples, no native input."""
from pathlib import Path
import sys,itertools,math,random
from fractions import Fraction as F
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import six_math as m,six_independent as b
def dot(a,c):return sum(x*y for x,y in zip(a,c,strict=True))
def projection():
    pairs=list(itertools.product(range(3),repeat=2))
    u=[(i-1)*(j-1) for i,j in pairs]
    constraints=[[int(x[d]==k) for x in pairs] for d in (0,1) for k in range(3)]+[u]
    near=[int(abs(2*i-2*j-1)==1) for i,j in pairs]
    prior=[]
    for v in constraints+[near]:
        a=list(map(F,v))
        for e in prior:a=[x-dot(a,e)*y/dot(e,e) for x,y in zip(a,e)]
        if any(a):prior.append(a)
    assert len(prior)==7
    w=[x/dot(a,a) for x in a]
    assert w==[F(z,14) for i,j,z in m.EDGES] and dot(near,w)==1 and dot(w,w)==F(9,7)
    assert all(not dot(w,v) for v in constraints)
    for a,b0,c,d in itertools.product([F(-1,8),0,F(1,8)],repeat=4):
        p=[F(1,3)+a+b0*t for t in (-1,0,1)]
        q=[F(2,3)+c+d*t for t in (-1,0,1)]
        assert dot(w,[p[i]*q[j]+(1-p[i])*(1-q[j]) for i,j in pairs])==0
    assert sum(w)==0
    v=[F(1,2)+F((2*i-7)**2,100) for i in range(1,7)]
    a=[v[i]*v[j]+(1-v[i])*(1-v[j]) for i,j,_ in m.EDGES]
    return dict(norm=str(dot(w,w)),curvature=float(dot(w,a)),lag1=float(dot(w,[x*t for x,t in zip(a,near)])),lag5=float(a[2]))

def examples():
    # Single anchored site with binary center and all attainable binary neighbor sums.
    # Swapping left and right for an individual line cannot change their sum.
    samples=[(0,0,0,l,x,r,0,0,0) for x in range(2) for l,r in ((0,0),(1,0),(1,1))]
    for idx,sextet in enumerate(itertools.product(samples,repeat=6)):
        c=m.count(sextet)
        d,v=b.reference(sextet)
        assert c==d
        score=m.point(c,1)
        b.close(score,v)
        assert score==m.point(m.count(sextet[::-1]),1)
    rng=random.Random(6022)
    lines=[tuple(rng.randrange(8) for _ in range(rng.randrange(24,40))) for _ in range(8)]
    rows=[]
    for i in range(3):
        s=lines[i:i+6]
        d,v=b.reference(s)
        assert d==m.count(s)
        b.close(v,m.point(m.count(s[::-1]),min(map(len,s))-8))
        rows.append(('q1-1',v))
    other=[('q1-2',[0]*11),('q2-1',[1]*11)]
    z=m.summary(rows+other)
    b.audit(rows+other,z)
    b.close(z['mean'],m.summary(rows*2+other)['mean'])
    assert abs(z['mean'][0]-(1+sum(t[0] for _,t in rows)/3)/3)<1e-12
    return idx+1
def blocks():
    r=F(1,10)
    p=[F(1,3),F(2,3)]
    z=defaultdict(F)
    for mask in itertools.product(range(2),repeat=5):
        # 1 means a fresh block. Sample every hidden block symbol in advance.
        mass=math.prod(1-r if v else r for v in mask)
        for latent in itertools.product((0,1),repeat=sum(mask)+1):
            seq=tuple(latent[sum(mask[:i])] for i in range(6))
            z[seq]+=mass*math.prod(p[x] for x in latent)
    assert sum(z.values())==1 and len(z)==64
    for s,v in z.items():
        assert v==p[s[0]]*math.prod(r*(x==y)+(1-r)*p[y] for x,y in zip(s,s[1:]))
    return len(z)
def forecast():
    p=[F(19,40)]+[F(3,40)]*7
    r=F(1,10)
    out={}
    for name,t in [('independent',0),('persistent',r)]:
        z=0
        for i,x in enumerate(p):
            for j,y in enumerate(p):
                z+=float(x*(t*(i==j)+(1-t)*y))*math.log2(float((1-r)+r*(i==j)/y))
        other=math.fsum(float(x*(t+(1-t)*x))*math.log2(.9+.1/float(x))+
                        float(x*(1-t)*(1-x))*math.log2(.9) for x in p)
        assert abs(z-other)<1e-14
        out[name]=z
    return out

if __name__=='__main__':
    assert __debug__
    print(projection(),blocks(),forecast(),examples())
