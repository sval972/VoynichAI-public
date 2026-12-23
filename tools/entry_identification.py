"""V. Exact invented probability laws and partial verification."""
from itertools import product
from fractions import Fraction as Q
from collections import defaultdict,Counter
from math import comb

def prob(p,x):return p if x else 1-p

def table(mode):
    out=defaultdict(Q);loss=Q();together=Q()
    for y,h,a,b,r in product(range(2),repeat=5):
        e,f=(Q(h,5),Q(h,10)) if mode=='difficulty' else (Q(1,10),Q(1,20))
        mass=prob(e,a)*prob(e,b)*prob(f,r)/4
        u,v=y^a,y^b
        z=u if mode=='inherit' or (mode=='disputes' and u==v) else y^r
        out[u,v,z]+=mass
        loss+=mass*(z!=y);together+=mass*(u==v)
    assert sum(out.values())==1
    assert all(out[k]==out[tuple(1-i for i in k)] for k in out)
    assert sum(p for (i,j,k),p in out.items() if k)==Q(1,2)
    return tuple(out[k] for k in product(range(2),repeat=3)),loss,together

def bounds():
    # columns under adjudicated truth: (A,B,R) repeated, k initial agreements, audit first m of them.
    for n in range(1,6):
        for k in range(n+1):
            A=[0]*n
            B=[0]*k+[1]*(n-k)
            for m in range(k+1):
                visible=list(range(m))+list(range(k,n))
                stats=defaultdict(list)
                for truth in product(range(2),repeat=n):
                    trial=[A[i] if i<k else truth[i] for i in range(n)]
                    stats[tuple(truth[i] for i in visible)].append((sum(x!=z for x,z in zip(truth,trial)),sum(truth),sum(x!=z for x,z in zip(B,truth))))
                for key,triples in stats.items():
                    j=sum(key[:m]);a=sum(key[m:])
                    for x,col in zip([j,j+a,j+n-k-a],zip(*triples)):
                        assert min(col)==x and max(col)==x+k-m
    for n in range(1,10):
        for t in range(n+1):
            for m in range(n+1):
                hits=Counter(sum(a[:m]) for a in product(range(2),repeat=n) if sum(a)==t)
                probs={j:Q(comb(t,j)*comb(n-t,m-j),comb(n,m)) for j in hits}
                assert all(Q(hits[j],comb(n,t))==p for j,p in probs.items())
                if m:assert sum(j*p/m for j,p in probs.items())==Q(t,n)
    assert (comb(70,10)/comb(80,10))<1
def check():
    results=[table(mode) for mode in ['independent','difficulty','disputes','inherit']]
    assert [u for _,u,w in results]==[Q(1,20),Q(1,20),Q(19,1000),Q(1,10)]
    assert [w for _,u,w in results]==[Q(82,100),Q(84,100),Q(82,100),Q(82,100)]
    assert results[0][0][0]==Q(81*19+1,4000)
    for p,l,a in results:print([int(x*4000) for x in p],l,a)
    bounds()
    print('verified')
if __name__=='__main__':check()
