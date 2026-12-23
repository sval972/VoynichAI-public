"""Invented occurrences, exhaustive binary tables and published TRAIN totals only."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from math import comb


def loss_cap(t,n):
    assert 0 <= t <= n
    if not t:
        return F()
    return F(t*(n-t),n) if 2*t<=n else F(n,4)


def envelope(T,N,S):
    assert 0<=T<=N and 2*S<=N
    return loss_cap(T,N-2*max(0,S-T))


def phrase_options(lines):
    # One page. The first element of each line is supplied and left untouched.
    by=defaultdict(lambda:defaultdict(list))
    for i,row in enumerate(lines):
        for j in range(2,len(row)):
            left,right=row[j-1:j+1]
            if left!=right:
                by[left,right][i].append((i,j))
    # Independent enumeration of all eligible occurrence matches, without word IDs.
    matches=set()
    for i,k in combinations(range(len(lines)),2):
        for j in range(2,len(lines[i])):
            for h in range(2,len(lines[k])):
                a,b=lines[i][j-1:j+1]
                if a!=b and lines[k][h-1:h+1]==(a,b):
                    matches.add(frozenset(((i,j),(k,h))))
    assert len(matches)==sum(a*b for rows in by.values()
                             for a,b in combinations(map(len,rows.values()),2))
    for anchors in product(*by.values()):
        removed=[]
        charges=[]
        for chosen,rows in zip(anchors,by.values(),strict=True):
            keep=rows[chosen][0]
            for i,positions in rows.items():
                if i!=chosen:
                    for pos in positions:
                        removed.append(pos)
                        charges.append(frozenset((keep,pos)))
        assert len(set(removed))==len(removed)==len(set(charges))<=len(matches)
        assert set(charges)<=matches
        yield len(removed),len(matches)


def phrase_checks():
    cases=0
    # Exhaust independent initial words too, with multiple hits and overlapping edges.
    for lines in combinations_with_replacement(product((0,1),repeat=5),3):
        for _ in phrase_options(lines):
            cases+=1
    # Three vs one copies. A distinct line-pair or distinct phrase count would fail.
    assert set(phrase_options(((9,0,1,2,0,1,3,0,1),(8,0,1))))=={(1,3),(3,3)}
    # Equal words, reversed order, repetition on one line, first-junction-only repeats.
    for lines in (((2,1,1),(3,1,1)),((0,1,2),(0,2,1)),((0,1,2,1,2),),
                  ((0,1,2),(0,1,3))):
        assert list(phrase_options(lines))==[(0,0)]
    # Within a page, an overlapping alternative can remove both adjacent junctions.
    assert (2,2) in set(phrase_options(((8,1,2,3),(9,1,2,3))))
    print("page/retention choices",cases)


def tables(n):
    for a in range(n+1):
        for b in range(n-a+1):
            for c in range(n-a-b+1):
                yield a,b,c,n-a-b-c


def excess(row):
    # Order 00,01,10,11.
    u,v,w,x=row
    return x-F((w+x)*(v+x),sum(row)) if sum(row) else F()


def check_tables():
    count=negative=exhausted=0
    worst={}
    pooled={}
    for n in range(1,13):
        for row in tables(n):
            u,v,w,x=row
            variable=0<v+x<n and 0<w+x<n
            old=excess(row)
            assert old==F(u*x-v*w,n)
            for deltas in product(*(range(a+1) for a in row)):
                t=sum(deltas)
                left=tuple(x-y for x,y in zip(row,deltas))
                loss=old-excess(left)
                if not variable:
                    assert loss==0
                assert abs(loss)<=loss_cap(t,n)
                count+=1
                negative+=old<0
                exhausted+=t==n
                worst[n,t]=max(worst.get((n,t),F()),loss)
                if n<=6 and variable:
                    pooled[n,t]=max(pooled.get((n,t),-n),loss)
    assert count==comb(20,8)-1 and negative and exhausted
    for (n,t),loss in worst.items():
        assert loss==(F(t*(n-t),n) if 2*t<=n else F(n*n//4,n))
    print("binary table/deletion counts, negative, exhausted",count,negative,exhausted)
    # Exact max loss for each (n,t) above, so testing products of the maxima covers
    # every constituent binary table and deletion with that shape.
    checks=0
    for k in range(1,5):
        for rows in combinations_with_replacement(pooled,k):
            N=sum(n for n,t in rows)
            T=sum(t for n,t in rows)
            loss=sum(pooled[pair] for pair in rows)
            actual=sum(n for n,t in rows if t)
            assert loss<=loss_cap(T,actual)<=envelope(T,N,k)
            checks+=1
    print("pooled shapes",checks)


def published():
    for w,N,S,M,obs,mean,d in (("ZL",420,94,46,728,"685.159295","42.840705"),
                              ("IT",1598,273,220,1600,"1467.221130","132.778870")):
        d=F(d)
        assert obs-F(mean)==d
        lo,hi=d-F(1,2000000),d+F(1,2000000)
        caps=[envelope(t,N,S) for t in range(N+1)]
        assert all(a<=b for a,b in zip(caps,caps[1:]))
        k=next(i for i,z in enumerate(caps) if z>=lo)
        assert caps[k-1]<lo<=hi<=caps[k]
        # Independent integer construction for these T<S: use one deletion per stratum,
        # split available slots as evenly as possible among those touched.
        # A check on the relaxed threshold, not an actual attainable deletion.
        q,r=divmod(N-2*(S-k),k)
        assert q>=2 and k<S
        sizes=[q]*(k-r)+[q+1]*r
        assert sum(sizes)+2*(S-k)==N
        assert sum(excess((s-1,0,0,1)) for s in sizes)>=hi
        print(w,"necessary T",k)
        for t in (k-1,k,M):
            print("T, touched ceiling, loss bound, conservative residual",
                  t,N-2*max(S-t,0),caps[t],float(caps[t]),lo-caps[t],float(lo-caps[t]))


if __name__=="__main__":
    assert __debug__
    phrase_checks()
    check_tables()
    published()
