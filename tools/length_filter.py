"""Y. No intake. Exact selection under invented division probabilities."""
import sys,itertools,math
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import length_stock as f
from move_editor import parse
P=[F(k,100) for k in [5,10,20,30]]
def closed(m,p):
    n=m-1
    return p*(1-(1-p)**(n-1))/(1-(1-p)**n-n*p*(1-p)**(n-1))
def independent(ps,j):
    t=ps[:j]+ps[j+1:];p=ps[j]
    a=math.prod(1-q for q in t)
    b=a*sum(q/(1-q) for q in t)
    return p*(1-a)/(1-a-(1-p)*b)
def dp(ps,j):
    # Track full distribution of non-focal counts and observed center.
    s={(0,0):F(1)}
    for k,v in enumerate(ps):
        r=defaultdict(F)
        for (n,y),p in s.items():
            r[n,y]+=p*(1-v)
            r[n+(j!=k),y+(j==k)]+=p*v
        s=r
    return summary(s)
def summary(s):
    assert sum(s.values())==1
    out=[]
    for a in (lambda n,y:n+y>=2,lambda n,y:n>=2,lambda n,y:True):
        v=sum(p for (n,y),p in s.items() if a(n,y))
        out.append(sum(p for (n,y),p in s.items() if a(n,y) and y)/v if v else None)
    return out
def hetero(m,p):
    j=m//2-1
    return [p if i==j else F(1,4) if min(i+1,m-i-1)<=3 else F(1,12) for i in range(m-1)],j
def brute(ps,j):
    mult=math.lcm(*(p.denominator for p in ps))
    w=[[int((1-p)*mult),int(p*mult)] for p in ps]
    z=defaultdict(int)
    for y in itertools.product((0,1),repeat=len(ps)):
        z[sum(y)-y[j],y[j]]+=math.prod(v[k] for k,v in zip(y,w))
    return summary({k:F(v,mult**len(ps)) for k,v in z.items()})
def tests():
    for m in range(3,15):
        for p in P:
            for ps,j in [([p]*(m-1),m//2-1),hetero(m,p)]:
                a=dp(ps,j)
                assert a==brute(ps,j) and a[0]==independent(ps,j) and a[2]==p
                if len(ps)>=3:assert a[1]==p
                if len(set(ps))==1:assert a[0]==closed(m,p)
    for w in f.W:
        for mark in ['','.']:
            t='abcd'+mark+'efgh.i'
            assert (parse(t,w)[1]=='strict')==bool(mark)
            assert parse(t+'.j',w)[1]=='strict'
            assert parse(t+'.j',w,'T0')[1]!='strict'
            assert parse(t+'.?',w)[1]!='strict'
            assert parse(t+',j',w)[1]=='spacing'
        assert parse('abcd,efgh.i',w)[1]=='spacing'
    # Two latent states, eight-letter center and exactly two positively correlated outside choices.
    S={(2,1):F(1,2),(0,0):F(1,2)}
    assert summary(S)==[1,1,F(1,2)]
def calc():
    out={}
    for name in ('iid','varied'):
        for p in P:
            def prob(m):
                v,j=hetero(m,p)
                if name=='iid':v=[p]*(m-1)
                a=dp(v,j)
                assert a[0]==independent(v,j) and a[1:]==[p,p]
                return a[0]
            for m in (12,20,32,44):
                x=prob(m);a,b=[x-prob(m+h) for h in (8,16)]
                out[f'{name}-{m}-{p}']=[str(z) for z in (x,a,b)]
            print(name,p,[[round(float(F(x)),7) for x in out[f'{name}-{m}-{p}'][1:]] for m in (12,20,32,44)])
    return out
if __name__=='__main__':
    f.safe();tests();z=calc()
    if sys.argv[1:]==['write']:f.put('sieve',z)
    else:assert sys.argv[1:]==['check'] and z==f.read('sieve')
