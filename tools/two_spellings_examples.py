"""Exact checks of published TRAIN contrasts and invented distributions only."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations,product,permutations
from math import comb,prod
from random import Random
from time import process_time

# E1853 report in 1/10000: own, cross, mixed, final reduction, body reduction.
TABLE={'ZL':(2320,2132,2226,1260,1448),'IT':(973,471,722,695,1197)}
# K equiprobable words (or h fixed hits), r in tenths, mass in 1/100000.
CLASSES={
    'IT':[(75,5,31650),(150,2,19427),(40,10,21025),(5,9,27898)],
    'ZL':[(45,1,8418),(35,9,20119),(25,6,53386),(10,5,18077)],
    'range':[(30,6,53006),(5,6,6571),(45,7,33461),(15,4,6962)],
    'fixed':[(2,7,30617),(3,7,21707),(2,6,37351),(1,5,10325)]}


def published(g,y,x):
    return g,x-y,(g+x-y)/2,x-g,y


def score(g,y,x):
    return g-y/2+x/4


def contrasts(vals):
    u,v,w,t=vals
    return t-u,v-u,w-u


def component(p,r,m,shared=True):
    u=(1-p)**m
    v=(1-p*r)**m
    q=1-r
    t=r*v+q*(1-p*q)**m
    return u,(v if shared else Q(1)),(r*u+q if shared else Q(1)),t


def masses(words):
    assert sum(words.values())==1 and all(x>=0 for x in words.values())
    return tuple(words.items())


def direct(qry,stock,n,m):
    # Explicit independent full stock, every subset of its labelled indices,
    # and independent query. Count equal spellings as distinct occurrences.
    ans=Q(0)
    for s in product(masses(stock),repeat=n):
        weight=prod(v for x,v in s)/comb(n,m)
        for ids in combinations(range(n),m):
            seen={s[i][0] for i in ids}
            ans+=weight*sum(v for x,v in masses(qry) if x not in seen)
    return ans


def tiny():
    cases=0
    for p,r,shared in product([Q(0),Q(1,3),Q(1)],[Q(0),Q(1,2),Q(9,16),Q(1)],(False,True)):
        b={'b':p,'c':1-p}
        f={'b' if shared else 'a':p*r,'z':p*(1-r),'c':1-p}
        for m in range(1,4):
            measured=[direct(a,d,3,m) for a,d in product([b,f],repeat=2)]
            x=component(p,r,m,shared)
            assert measured==[p*v+(1-p)*p**m for v in x]
            if r in (0,1):
                assert x[0]==x[3]
            cases+=1
    # Coalesced body forms violate cross-word disjointness even though final
    # emission is deterministic. Equal K=60 probability per word.
    assert score((Q(59,60))**20,Q(1),Q(1))>Q(24,100)
    assert direct({'b':Q(1)},{'b':Q(1)},3,2)==0
    # Cross-only collision. Swap names of equiprobable labels deterministically.
    b={'x':Q(1,2),'y':Q(1,2)}
    assert direct(b,b,3,2)==Q(1,4)!=component(Q(1,2),Q(0),2)[1]
    print('tiny menus',cases)


def rounding():
    e=Q(1,20000)
    # g, f, y, c. Vertices of cube sliced by g+f-y=c.
    errors=[(g,y,g+f) for g,f,y in product((-e,e),repeat=3) if abs(g+f-y)<=e]
    assert max(score(*z) for z in errors)==-min(score(*z) for z in errors)==3*e/2
    assert all(max(map(abs,published(*z)))<=e for z in errors)
    for panel,data in TABLE.items():
        g,c,m,f,y=[Q(z,10000) for z in data]
        x=g+f
        assert published(g,y,x)==(g,c,m,f,y)
        l=score(g,y,x)
        assert 4*l==4*g+c-y
        print(panel, 'G Y X L and tight range',*[float(v) for v in (g,y,x,l,l-3*e/2,l+3*e/2)])
        if panel=='ZL':
            delta=l-3*e/2-Q(6,25)
            assert delta==Q(361,40000)
            for d,move in [(Q(7,4),(-1,1,-1)),(Q(3,2),(-1,1,0))]:
                assert score(*[Q(a) for a in move])==-d
                print('minimum displacement',delta/d)
        else:
            assert l+3*e/2<Q(6,25)


def class_vector(name,k,j):
    r=Q(j,10)
    q=1-r
    if name=='fixed':
        return (r*q**k+q*r**k,q**k,q)
    n=2 if name=='ZL' else 1
    p=Q(1,k)
    g0=(1-p)**60
    v=(1-p*r)**60
    return (r*v+q*(1-p*q/n)**60-g0,v-g0,q*(1-g0))


def independent(name,k,j):
    # Check using all vocabulary entries and marginalizing the number of
    # latent hits before drawing within-word forms.
    fixed=name=='fixed'
    alphabet=60//k if fixed else k
    n=2 if name=='ZL' else 1
    b={(i,0):Q(1,alphabet) for i in range(alphabet)}
    f={(i,a):Q(j,10*alphabet) if a==0 else Q(10-j,n*10*alphabet)
       for i in range(alphabet) for a in range(n+1)}
    if fixed:
        hits={k:Q(1)}
    else:
        hits={h:Q(comb(60,h)*(alphabet-1)**(60-h),alphabet**60) for h in range(61)}
    assert sum(hits.values())==1
    def lookup(query,train):
        masses(train)
        cache={}
        total=Q(0)
        for word,w in masses(query):
            t=train.get(word,Q(0))*alphabet
            if t not in cache:
                cache[t]=sum(v*(1-t)**h for h,v in hits.items())
            total+=w*cache[t]
        return total
    return [lookup(q,t) for q,t in product([b,f],repeat=2)]


def det(columns):
    u,(a,b,c),(d,e,f)=columns
    return u[0]*(b*f-c*e)+u[1]*(c*d-a*f)+u[2]*(a*e-b*d)


def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))


def bary(v,t):
    cols=[sub(x,v[-1]) for x in v[:-1]]
    z=det(cols)
    if not z:
        return None
    w=[det(cols[:i]+[sub(t,v[-1])]+cols[i+1:])/z for i in range(3)]
    return w+[1-sum(w)]


def combination(v,w):
    return tuple(sum(q[i]*a for q,a in zip(v,w,strict=True)) for i in range(len(v[0])))


def mixtures(stop):
    for name,entries in CLASSES.items():
        g,c,m,f,y=[Q(z,10000) for z in TABLE['IT' if name=='IT' else 'ZL']]
        if name=='range':
            g=Q(1,5)
        target=g,y,g+f
        # Reproduce bounded search proposals. Floating point only suggests
        # a tetrahedron, never certifies inclusion.
        ks=[1,2,3] if name=='fixed' else [5,10,15,20,25,30,35,40,45,50,60,75,100,125,150,200]
        grid={(k,j):tuple(map(float,class_vector(name,k,j))) for k in ks for j in range(1,11)}
        rng=Random(301)
        for draw in range(1000):
            offer=rng.sample(list(grid),4)
            w=bary([grid[t] for t in offer],tuple(map(float,target)))
            if w and min(w)>.05:
                break
        else:
            raise ValueError('search inconclusive')
        assert offer==[(k,j) for k,j,z in entries]
        vectors=[class_vector(name,k,j) for k,j,z in entries]
        raw=[independent(name,k,j) for k,j,z in entries]
        assert [contrasts(x) for x in raw]==vectors
        exact=bary(vectors,target)
        assert min(exact)>0 and sum(exact)==1 and combination(vectors,exact)==target
        simple=[Q(z,100000) for k,j,z in entries]
        assert min(simple)>0 and sum(simple)==1
        combined=combination(raw,simple)
        check=published(*contrasts(combined))
        err=max(abs(a-b) for a,b in zip(check,published(*target)))
        assert err<Q(1,20000)
        if name=='range':
            assert Q(1188,10000)<check[0]<Q(3437,10000)
            assert Q(1096,10000)<check[2]<Q(3309,10000)
        print(name,draw+1,'max reported-coordinate error',float(err),flush=True)
        assert process_time()<stop


def finite():
    # One hit in 20, both roles. Page representation can be one per page.
    r=Q(9,16)
    q=1-r
    assert score(2*r*q,q,q)==Q(49,128)
    # Single-hit inclusion with a larger fixed stock, m/N not necessarily 1.
    for n,m in ((20,20),(25,20),(62,60)):
        miss=Q(comb(n-1,m),comb(n,m))
        v=r*miss+q
        t=(r*r+q*q)*miss+2*r*q
        assert score(*contrasts((miss,v,v,t)))==Q(49*m,128*n)
    # Sixty fitting pages, each page a different word, two copies per
    # role. The actual round-robin rule consumes exactly its first round.
    caps=[2]*60
    quotas=[0]*60
    for _ in range(max(caps)):
        for i,c in enumerate(caps):
            if sum(quotas)<60 and quotas[i]<c:
                quotas[i]+=1
    assert quotas==[1]*60
    def avoid(t):
        return prod((1-v*t)**n for v,n in zip([1]+[0]*59,quotas))
    assert avoid(1)==0 and avoid(r)==q
    assert r*avoid(r)+q*avoid(q)-avoid(1)==2*r*q
    hits=[Q(comb(2,i)*comb(118,60-i),comb(120,60)) for i in range(3)]
    assert sum(hits)==1 and hits[1]/2+hits[2]/4==Q(299,952)
    # E1854, rounding constraints jointly for each separate table row.
    eps=Q(1,200000)
    for pooled,balanced,diff in [(25645,25242,404),(9369,11194,-1825)]:
        a,b,c=[Q(x,100000) for x in (pooled,balanced,diff)]
        ar=(max(a-eps,b+c-2*eps),min(a+eps,b+c+2*eps))
        br=(max(b-eps,a-c-2*eps),min(b+eps,a-c+2*eps))
        assert ar[0]<=ar[1] and br[0]<=br[1]
        print('separate pooled and balanced',list(map(float,ar)),list(map(float,br)))
        if pooled==25645:
            assert ar[0]-Q(25618,100000)==Q(27,100000)
            assert (br[0]-Q(25203,100000))/Q(25618-25203,100000)==Q(77,830)
            assert (br[0]-Q(25241,100000))/Q(25618-25241,100000)==Q(1,754)
    # Common iid own gap achievable levels at balanced and pooled exposures.
    for m,k in ((20,14),(50,36)):
        own=component(Q(1,k),Q(1,2),m)
        g=own[3]-own[0]
        assert g>Q(25242,100000)
        print('own',m,k,float(g))
    # One slot at m=20, deterministic latent word, two equally likely spellings.
    # All final fit tosses outside, independent query. Count alt as 1.
    def realized(a,n,z):
        u=0
        v=int(a==n)
        w=z
        t=int(a==0 if z else a==n)
        return Q(t)-Q(v,2)+Q(w,4)
    count=sum(comb(20,a) for a in range(21) for z in (0,1) if realized(a,20,z)>Q(6,25))
    assert Q(count,2**21)==Q(1,2)
    expectation=sum(comb(20,a)*realized(a,20,z) for a in range(21) for z in (0,1))/2**21
    assert expectation==score(*contrasts(component(Q(1),Q(1,2),20)))==Q(1,8)+Q(1,2**21)
    # Five folds with five lines each. Use all 20 other final occurrences.
    total=0
    for aa in product(range(6),repeat=5):
        s=sum(aa)
        # 4 * sum of line contrasts. All deterministic body lookups present.
        v=sum(4*(a if s-a==0 else 5-a if s-a==20 else 0)-10*(s-a==20)+a for a in aa)
        if v>24:
            total+=prod(comb(5,a) for a in aa)
    assert total==35
    print('five-fold tail',Q(total,2**25))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit(2)
    stop=process_time()+15
    tiny()
    rounding()
    mixtures(stop)
    finite()
    assert process_time()<stop
