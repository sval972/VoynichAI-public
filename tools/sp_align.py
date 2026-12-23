import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sp_base import *
def grid(x,y):
    D=[list(range(len(y)+1))]
    for i,a in enumerate(x):
        v=[i+1]
        for j,b in enumerate(y):v.append(min(v[-1]+1,D[i][j+1]+1,D[i][j]+(a!=b)))
        D.append(v)
    return D
def align(x,y):
    A=grid(x,y);B=grid(x[::-1],y[::-1])
    return [{j for j,c in enumerate(row) if c+B[len(x)-i][len(y)-j]==A[-1][-1]} for i,row in enumerate(A)]
def classify(x,y):
    # Ordinary divisions disappear. Exactly one internal interruption on each side.
    def split(a):
        a=a.replace('.','').replace(',','')
        if a.count('|')!=1 or a.startswith('|') or a.endswith('|'):return None
        return a.replace('|',''),a.index('|')
    u,v=split(x),split(y)
    if u is None or v is None:return 'unmappable'
    a,i=u;b,j=v
    Q=align(a,b)[i]
    if not any(0<k<len(b) for k in Q):return 'unmappable'
    if len(Q)>1:return 'ambiguous'
    return 'unique match' if j in Q else 'unique other'
def brute(x,y):
    n=len(x);m=len(y);best=n+m+1;U=set()
    def walk(i,j,c,p):
        nonlocal best,U
        if c>best:return
        if (i,j)==(n,m):
            if c<best:best=c;U=set()
            U.update(p);return
        if i<n and j<m:walk(i+1,j+1,c+(x[i]!=y[j]),p+[(i+1,j+1)])
        if j<m:walk(i,j+1,c+1,p+[(i,j+1)])
        if i<n:walk(i+1,j,c+1,p+[(i+1,j)])
    walk(0,0,0,[(0,0)])
    return [{j for k,j in U if k==i} for i in range(n+1)]
def test():
    strings=[''.join(v) for n in range(6) for v in itertools.product('ab',repeat=n)]
    hist=Counter()
    for x,y in itertools.product(strings,repeat=2):
        A=align(x,y);B=align(y,x)
        assert A==brute(x,y)
        assert all((j in v)==(i in w) for i,v in enumerate(A) for j,w in enumerate(B))
        for i,v in enumerate(A):
            if 0<i<len(x):
                hist['none' if not v&set(range(1,len(y))) else 'unique' if len(v)==1 else 'ambiguous']+=1
    assert classify('a|a','a|aa')=='ambiguous'
    assert align('ab','acdb')[1]=={1,2,3}
    assert align('acdb','ab')[2]=={1}
    assert classify('a.c|d,b','a|b')=='unique match'
    assert classify('a|bc','ab|c')=='unique other'
    for a in ('|ab','ab|','a||b','ab'):assert classify(a,'a|b')=='unmappable'
    print(hist);return hist
def upper(n,k):
    if k>=n:return 1.
    def cdf(p):return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))
    a=0;b=1
    for _ in range(70):
        p=(a+b)/2
        if cdf(p)>.05:a=p
        else:b=p
    assert abs(cdf(b)-.05)<1e-11
    return b
def population(mode,hard):
    p=F(1+hard,10);e=F(1,20)
    def prob(x,p):return p if x else 1-p
    C=Counter()
    for a,b,f in itertools.product([0,1],repeat=3):
        z=prob(a,p)*prob(b,p)*prob(f,e)
        j={'independent':b,'copy':a,'extra':a^f}[mode]
        C['disagree']+=z*(a!=j);C['first']+=z*a;C['second']+=z*j;C['shared']+=z*a*j
    return C
def sim(sizes,mode):
    r=rng('location',mode)
    # Sheet-level type shared. Pool retained rows over books. Estimate ratio MC error by book.
    P,Q=[population(mode,h) for h in (0,1)]
    target={k:(9*P[k]+5*Q[k])/14 for k in P}
    raw={k:(P[k]+Q[k])/2 for k in P}
    stats=[]
    for book in range(4000):
        n=f=s=d=c=0
        for count in sizes:
            h=r.randrange(2)
            for i in range(count):
                if r.random()>[.9,.5][h]:continue
                n+=1;truth=r.randrange(2)
                x=truth^(r.random()<[.1,.2][h])
                y=truth^(r.random()<[.1,.2][h]) if mode=='independent' else x^(mode=='extra' and r.random()<.05)
                f+=x!=truth;s+=y!=truth;d+=x!=y;c+=x==y!=truth
        stats.append(dict(first=f,second=s,disagree=d,shared=c,n=n))
    N=sum(z['n'] for z in stats);out={}
    for k,t in target.items():
        rate=sum(z[k] for z in stats)/N
        se=math.sqrt(sum((z[k]-rate*z['n'])**2 for z in stats)*len(stats)/(len(stats)-1))/N
        assert abs(rate-t)<=6*se+1e-12
        out[k]=[str(raw[k]),str(t),rate,se]
    return out
def main():
    G=get('location');n=G['common']
    Z=dict(exhaustive=test(),simulation={k:sim(G['sizes'],k) for k in ('independent','copy','extra')})
    # All binary tables with fixed disagreement and different rates of shared errors.
    for b in range(20):
        obs=Counter()
        for truth in [0,1]:
            for u,v,c in [(0,0,19-b),(1,1,b),(1,0,1)]:obs[truth^u,truth^v]+=c
        assert sorted(obs.values())==[1,1,19,19]
    Z['upper']={size:[upper(size,k) for k in range(3)] for size in [n,len(G['sizes']),len(G['gatherings'])]}
    assert abs(Z['upper'][n][0]-(1-.05**(1/n)))<1e-12
    Z['missing']={m:[(m-n+k)/m for k in range(3)] for m in (178,109,184)}
    print(Z);put('align',Z)
if __name__=='__main__':
    safe();main()
