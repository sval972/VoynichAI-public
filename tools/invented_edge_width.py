"""No inputs. Exact one-sided upper envelope and finite checks on invented margins."""
from fractions import Fraction as F
from itertools import combinations_with_replacement,combinations,product
from math import comb,prod
from functools import cache

SIZE=F(1,20)
POWER=F(4,5)
Q=1<<48


def weights(n,a,b):
    # p = a/(a+b). Integer binomial masses up to a common factor.
    return [comb(n,j)*a**j*b**(n-j) for j in range(n+1)]


def tail(w,k):
    return F(sum(w[k:]),sum(w))


def tilt(w,r):
    return [x*r**j for j,x in enumerate(w)]


@cache
def bracket(n,k,size):
    assert 1<=k<=n and 0<size<1
    lo,hi=0,Q
    while hi-lo>1:
        a=(hi+lo)//2
        t=sum(comb(n,j)*a**j*(Q-a)**(n-j) for j in range(k,n+1))
        if size.denominator*t<=size.numerator*Q**n:
            lo=a
        else:
            hi=a
    assert tail(weights(n,lo,Q-lo),k)<=size<tail(weights(n,hi,Q-hi),k)
    return lo,hi


def fmt(a,b):
    return '%d..%d'%(a*10**10//1,-(-b*10**10//1))


def boxes(w,r):
    out=[]
    for k in range(1,w+1):
        x,y=bracket(w,k,SIZE)
        a,b=(tail(weights(w,r*p,Q-p),k) for p in (x,y))
        assert b-a<F(1,10**10)
        out.append((a,b,k,x))
    return out


def critical(r):
    # Scan all smaller widths. Keep the winner and a strict runner-up upper bound.
    last=F(0)
    for w in range(1,81):
        candidates=boxes(w,r)
        a,b,k,x=max(candidates)
        runner=max((hi for _,hi,j,_ in candidates if j!=k),default=F(0))
        assert a>runner and a>last
        last=b
        assert b<POWER or a>=POWER
        if a>=POWER:
            for n in (w-1,w):
                lo,hi,j,p=max(boxes(n,r))
                print('r,w,k,p_numerator,scaled_power',r,n,j,p,fmt(lo,hi))
            return w
    raise AssertionError


def verify_break(r,w):
    # Independent direction. Solve T_k(q)=.8 under the tilted law by
    # repeated convolution. Transform back and test SIZE on the null side.
    def repeated(n,a,b,k):
        row=[1]
        for _ in range(n):
            row=[b*x+a*y for x,y in zip(row+[0],[0]+row)]
        return F(sum(row[k:]),(a+b)**n)
    D=10**10
    for n in (w-1,w):
        successes=[]
        for k in range(1,n+1):
            a,b=0,D
            while a+1<b:
                u=(a+b)//2
                if repeated(n,u,D-u,k)<POWER:
                    a=u
                else:
                    b=u
            lo=repeated(n,a,r*(D-a),k)
            hi=repeated(n,b,r*(D-b),k)
            assert lo>SIZE or hi<=SIZE
            if hi<=SIZE:
                successes.append(k)
        assert bool(successes)==(n==w)
        print('reverse check',r,n,successes)


def varied_vector():
    # A four-cycle repeated four times. One mark per vertex on each side.
    for y,expected in [((1,0,0,1),0),((1,0,1,0),8)]:
        assert sum(y[:2])==sum(y[2:])==1
        h=[y[0]+y[3],y[1]+y[2]]*4
        assert sum(min(i,2-i) for i in h)==expected
        overlaps=[]
        for x in product((0,1),repeat=8):
            q=[(x[j],x[j+1],1-x[j+1],1-x[j]) for j in range(0,8,2)]
            overlaps.append(sum(sum(u*v for u,v in zip(y,p)) for p in q))
        assert max(overlaps)-min(overlaps)==expected
        assert (20*overlaps.count(max(overlaps))<=len(overlaps))==bool(expected)


def enumerate_counts(ps):
    out=[0]*(1+len(ps))
    for v in product((0,1),repeat=len(ps)):
        out[sum(v)]+=prod(p if i else 20-p for i,p in zip(v,ps))
    assert sum(out)==20**len(ps)
    return out


def check_law(w,homogeneous=None):
    start=next(i for i,m in enumerate(w) if m)
    end=max(i for i,m in enumerate(w) if m)
    n=end-start
    a=w[start:end+1]
    assert min(a)>0
    for j in range(1,n):
        assert a[j]**2*comb(n,j-1)*comb(n,j+1)>=a[j-1]*a[j+1]*comb(n,j)**2
    for r in (2,4):
        b=tilt(a,r)
        # Fixed shift cancels including the null and the tilt.
        for k in range(1,n+1):
            size=tail(a,k)
            assert tail(w,start+k)==size and tail(tilt(w,r),start+k)==tail(b,k)
            if homogeneous is None:
                p,q=bracket(n,k,size)
                # Binomial conditional tilt means increase with p on each side.
                low,high=weights(n,p,Q-p),weights(n,q,Q-q)
                assert sum(b[k:])*sum(low[k:])<=sum(tilt(low,r)[k:])*sum(a[k:])
                assert sum(b[:k])*sum(high[:k])>=sum(tilt(high,r)[:k])*sum(a[:k])
            else:
                assert [v*20**n for v in a]==[v*sum(a) for v in weights(n,homogeneous,20-homogeneous)]
            if size<=SIZE:
                upper=bracket(n,k,SIZE)[1]
                assert tail(b,k)<=tail(weights(n,r*upper,Q-upper),k)
    return n


def checks():
    laws=tests=0
    for w in range(7):
        for ps in combinations_with_replacement((1,4,10,13,16),w):
            tests+=check_law(enumerate_counts((0,*ps,20)),ps[0] if len(set(ps))==1 else None)
            laws+=1
    # Direct labeled allocations for single vertices and all unordered pairs of them.
    vertices=[]
    for n in range(1,6):
        for m,h in product(range(n+1),repeat=2):
            scores=[sum(i<h for i in v) for v in combinations(range(n),m)]
            a=[scores.count(i) for i in range(max(scores)+1)]
            assert a==[comb(h,i)*comb(n-h,m-i) for i in range(min(h,m)+1)]
            assert check_law(a)==min(m,n-m,h,n-h)
            vertices.append(scores)
    seen=set()
    for x,y in combinations_with_replacement(vertices,2):
        scores=[a+b for a,b in product(x,y)]
        w=tuple(scores.count(i) for i in range(max(scores)+1))
        if w not in seen:
            # Avoid a numerical bracket at exact binomial equality.
            pos=[i for i,t in enumerate(w) if t]
            a=w[min(pos):max(pos)+1]
            n=len(a)-1
            p=F(sum(i*m for i,m in enumerate(a)),max(1,n)*sum(a))
            exact=weights(n,p.numerator,p.denominator-p.numerator)
            if [F(t,sum(a)) for t in a]==[F(t,sum(exact)) for t in exact]:
                for r in (2,4):
                    assert tail(tilt(w,r),min(pos))==1
                    for k in range(1,n+1):
                        assert tail(tilt(a,r),k)==tail(tilt(exact,r),k)
            else:
                check_law(w)
            seen.add(w)
    print('heterogeneous grid including limits, splits, vertices, two-vertex histograms',laws,tests,len(vertices),len(seen))


if __name__=='__main__':
    assert __debug__
    checks()
    varied_vector()
    for r in (4,2):
        w=critical(r)
        print('first envelope at 80%',w)
        verify_break(r,w)
        for n in (6,24,48):
            a,b,k,_=max(boxes(n,r))
            print('ceiling r,w,k,scaled_power',r,n,k,fmt(a,b))
