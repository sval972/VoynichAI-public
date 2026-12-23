"""Independent-triple orientation power. Rational bounds with integer likelihood ordering."""
from bisect import bisect_left
from fractions import Fraction as F
from itertools import product
from math import comb, prod
from time import process_time
import sys

DEN = 12500
W, L = (2121,1769), (1276,924)
TIE = DEN-sum(W)-sum(L)


def reverse_sums(a):
    out=[0]*(len(a)+1)
    for i in reversed(range(len(a))):
        out[i] = out[i+1]+a[i]
    return out


def law(n,w,l):
    return [comb(n,j)*w**j*l**(n-j) for j in range(n+1)]


def signs(N):
    success = 0
    for d in range(N+1):
        null = reverse_sums(law(d,1,1))
        cutoff = next(i for i,v in enumerate(null) if 20*v<=2**d)
        success += comb(N,d)*TIE**(N-d)*sum(comb(d,j)*sum(W)**j*sum(L)**(d-j)
                                              for j in range(cutoff,d+1))
    return F(success,DEN**N)


def sign_randomization_gain(N):
    # Spend precisely the unused level in the first excluded sign-count bin.
    gain=0
    for d in range(N+1):
        fair=reverse_sums(law(d,1,1))
        j=max(i for i,v in enumerate(fair) if 20*v>2**d)
        left=2**d-20*fair[j+1]
        assert 0<left<20*comb(d,j)
        gain+=comb(N,d)*TIE**(N-d)*left*sum(W)**j*sum(L)**(d-j)
    return F(gain,20*DEN**N)


def optimal(N, limit=10**11):
    # Skip rare margins, carrying their exact *joint* mass into the upper limit.
    full=DEN**N
    ranges = [[i for i,v in enumerate(law(N,w+l,DEN-w-l)) if limit is None or v*limit>=full]
              for w,l in zip(W,L)]
    first,second = ranges
    a,b = max(first),max(second)
    # Multiply every odds product by the same denominator. No logs or rounded ranks.
    odds = [[w**k*l**(h-k) for k in range(h+1)] for h,w,l in zip((a,b),W,L)]
    order = sorted((x*y,i,j) for i,x in enumerate(odds[0]) for j,y in enumerate(odds[1]))
    assert all(x[0]<y[0] for x,y in zip(order,order[1:]))
    ranks=[[] for _ in range(b+1)]
    for r,(_,i,j) in enumerate(order):
        assert len(ranks[j])==i
        ranks[j].append(r)
    col={n:(law(n,1,1),law(n,W[1],L[1])) for n in second}
    rows = covered = strict = det = rand20 = 0
    for m in first:
        tail = reverse_sums(law(m,1,1))
        alt = reverse_sums(law(m,W[0],L[0]))
        for n in second:
            d=m+n
            if d>N:
                continue
            rows+=1
            null,prob=col[n]
            size=2**d
            lo,hi=0,len(order)
            while hi>lo+1:
                mid=(lo+hi)//2
                total=sum(c*tail[bisect_left(ranks[j],mid,0,m+1)] for j,c in enumerate(null))
                if 20*total>size:
                    lo=mid
                else:
                    hi=mid
            _,i,j=order[lo]
            assert i<=m and j<=n
            idx=[bisect_left(ranks[t],hi,0,m+1) for t in range(n+1)]
            higher=sum(c*tail[k] for c,k in zip(null,idx))
            atoms=comb(m,i)*comb(n,j)
            assert 20*higher<size<20*(higher+atoms)
            weight=comb(N,m)*comb(N-m,n)*TIE**(N-d)
            covered+=weight*alt[0]*sum(prob)
            above=sum(c*alt[k] for c,k in zip(prob,idx))
            tied=W[0]**i*L[0]**(m-i)*W[1]**j*L[1]**(n-j)
            strict+=weight*above
            det+=weight*(above+(size//20-higher)*tied)
            rand20+=weight*(20*above+(size-20*higher)*tied)
    assert 0<=strict<=det and det*20<=rand20<=20*covered<=20*full
    return rows,F(full-covered,full),F(strict,full),F(det,full),F(rand20,20*full)


def tiny(N):
    # Build each of eight raw triple masses independently by mixing latent rates.
    rates=(F(4,25),F(17,25))
    def bit(v,r):
        return r if v else 1-r
    p={(t,a,b):sum(bit(t,r)*bit(a,r)*bit(b,s) for r,s in product(rates,repeat=2))/4
       for t,a,b in product(range(2),repeat=3)}
    assert sum(p.values())==1
    assert all(p[t,t,1-t]==F(W[t],DEN) and p[t,1-t,t]==F(L[t],DEN) for t in range(2))
    # Condition by ordered targets and unordered predictor pairs. Directly sort atoms.
    groups={}
    for panel in product(p,repeat=N):
        key=tuple((t,a+b) for t,a,b in panel)
        mass=prod((p[x] for x in panel),start=F(1))
        wins=sum(a==t and a!=b for t,a,b in panel)
        groups.setdefault(key,[]).append((mass,wins))
    fixed,det,rand,sign=F(0),F(0),F(0),F(0)
    for entries in groups.values():
        num=len(entries)
        entries.sort(reverse=True)
        cutoff=entries[num//20][0]
        fixed+=sum(v for v,w in entries if v>cutoff)
        used=sum(v for v,w in entries[:num//20])
        det+=used
        rand+=used+F(num%20,20)*cutoff
        sign+=sum(v for v,w in entries if 20*sum(u>=w for _,u in entries)<=num)
    _,rem,x,y,z=optimal(N,None)
    assert (rem,x,y,z,sign)==(0,fixed,det,rand,signs(N))


def show(N):
    start=process_time()
    simple=signs(N)
    rows,missing,*bounds=optimal(N)
    assert missing<F(1,10**8)
    # Outward rounding, in billionths of probability.
    def bracket(x,err=0):
        return int(x*10**9),-((-((x+err)*10**9))//1)
    print(N,"count cells",rows,"omitted mass",float(missing),
          "simple",bracket(simple),"strict, deterministic, randomized",
          [bracket(v,missing) for v in bounds],"CPU",round(process_time()-start,3))


if __name__=="__main__":
    if sys.argv[1:]==["tiny"]:
        for n in range(6):
            tiny(n)
        print("0 through 5 raw triples verified")
    elif sys.argv[1:]==["sign"]:
        for n in range(5):
            assert signs(n)+sign_randomization_gain(n)<=optimal(n,None)[-1]
        for n in (128,472):
            r=signs(n)+sign_randomization_gain(n)
            print(n,"randomized sign, billionths",int(r*10**9),-((-r*10**9)//1))
    else:
        assert sys.argv[1:] in (["128"],["472"])
        show(int(sys.argv[1]))
