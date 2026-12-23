"""Signed exact robustness deductions, in units of one integer denominator."""
from itertools import accumulate
import string_price


def extra(words,prices,den,limit,edges=False):
    # DP for at most h arbitrary or edge intervals. Each word resets eligible starts.
    if not limit:
        return 0
    n=sum(map(len,words))
    prefix=list(accumulate(prices,initial=0))
    old=[0]*(n+1)
    for _ in range(min(limit,n)):
        new=[0]
        start=0
        for w in words:
            end=start+len(w)
            best=first=old[start]-prefix[start]
            for i in range(start,end):
                best=max(best,old[i]-prefix[i])
                allowing=first if edges and i+1!=end else best
                new.append(max(new[-1],allowing+prefix[i+1]-den))
            start=end
        if old==new:
            break
        old=new
    return old[-1]


def discounts(words,p,den,b,c):
    if min(p)>=0:
        start=0
        scores=[]
        for w in words:
            z=start+len(w)
            scores.append(max(0,sum(p[start:z])-den))
            start=z
        scores.sort(reverse=True)
        return sum(scores[:b]),sum(scores[:2*c])
    return extra(words,p,den,b),extra(words,p,den,2*c,True)


def raw(words,k,p,den,b,c):
    assert all(type(x) is int and x>=0 for x in (k,b,c)) and 0<den and len(p)==sum(map(len,words))
    a,e=discounts(words,p,den,b,c)
    table=string_price.index(words)
    normal=string_price.evaluate(table,k,p,den)[0]-a-e
    inflated=string_price.evaluate(table,k+b+2*c,p,den)[0]
    return normal-c*den, inflated-c*den
