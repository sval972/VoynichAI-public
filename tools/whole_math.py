"""Exact paired benchmarks. Integer percentages throughout, no sources."""
import sys
from itertools import product
from math import comb,prod
from fractions import Fraction as F

def law(p):
    z=[F(1)]
    for t in p:
        z=[a*(1-t)+b*t for a,b in zip(z+[0],[0]+z)]
    return z
def binomial(n,p):return [comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)]
def conv(x,y):return [sum(a*y[k-i] for i,a in enumerate(x) if 0<=k-i<len(y)) for k in range(len(x)+len(y)-1)]
def win(x,y):return sum(a*(sum(y[:i])+y[i]/2) for i,a in enumerate(x))
def tails(z,k):return sum(z[k:])
def test():
    a,b=F(85,100),F(4,100)
    for N in range(1,8):
        for c in range(N):
            for t in (a,F(1,2),b,F(0)):
                base=conv(binomial(c,a),binomial(N-c-1,b))
                rows=[law([a]*c+[x]+[b]*(N-c-1)) for x in (b,t)]
                for d,z in zip((b,t),rows):
                    independent=[F(0)]*(N+1)
                    for v in product((0,1),repeat=N):
                        independent[sum(v)]+=prod(p if y else 1-p for p,y in zip([a]*c+[d]+[b]*(N-c-1),v))
                    assert z==independent
                for k in range(1,N+1):
                    assert tails(rows[1],k)-tails(rows[0],k)==(t-b)*base[k-1]
    assert compare_order(2,1,1,1)==F(2,3)
    # Binary half ties, same gap inventory at different rank thresholds.
    v=[9,8,6,5,3,2]
    assert v[2]==6 and v[5]==2

def compare_order(n,r,m,s):
    # Probability rth-largest from X exceeds sth-largest from Y for iid continuous observations.
    a=r+s-1
    return F(sum(comb(n,i)*comb(m,a-i) for i in range(r,a+1)),comb(n+m,a))

def continuous(N,k,x,y):
    # Two disjoint continuous intervals, same density within each for both rows.
    out=0
    for i,j in product(range(N+1),repeat=2):
        if i>=k and j>=k:z=compare_order(i,k,j,k)
        elif i<k and j<k:z=compare_order(N-i,k-i,N-j,k-j)
        else:z=int(i>=k)
        out+=x[i]*y[j]*z
    return out

def widths(N,c,a,b,t,k):
    def tail(p,j):
        return (1-p)*F(sum(x>=j for x in range(4)),4)+p*F(sum(x>=j for x in range(6,11)),5)
    d=[tails(law([tail(a,j)]*c+[tail(t,j)]+[tail(b,j)]*(N-c-1)),k) for j in range(12)]
    return [x-y for x,y in zip(d,d[1:])]

if __name__=='__main__':
    test()
    a,b=F(85,100),F(4,100)
    N,c,k=35,5,6
    z=conv(binomial(c,a),binomial(N-c-1,b))
    y=law([a]*c+[b]*(N-c))
    ty=widths(N,c,a,b,b,k)
    for t in (a,F(1,2),F(1,5),b,F(0)):
        x=law([a]*c+[t]+[b]*(N-c-1))
        credit=[F(1,2)+(tails(x,j)-tails(y,j))/2 for j in range(N+2)]
        assert credit[k]==F(1,2)+(t-b)*z[c]/2
        assert max(credit)==F(1,2)+max(F(0),t-b)*max(z)/2
        print('extra,low,high,paired,best cutoff,credit,continuous,pixel',float(t),float(tails(y,k)),float(tails(x,k)),
              float(credit[k]),credit.index(max(credit)),float(max(credit)),float(continuous(N,k,x,y)),
              float(win(widths(N,c,a,b,t,k),ty)))
    x=law([a]*c+[b]*(45-c))
    print('null with 45 vs 35 opportunities',float(tails(x,k)),float(F(1,2)+(tails(x,k)-tails(y,k))/2),
          float(win(widths(45,c,a,b,b,k),ty)))
