"""Independent interval and price certificate audit."""
import heapq
from functools import lru_cache
from itertools import accumulate
import string_price_audit


def extra(words,p,den,limit,edges):
    # Enumerate first interval explicitly on each word. Max-plus convolution between words.
    best=[0]*(limit+1)
    start=0
    for w in words:
        x=p[start:start+len(w)]
        start+=len(w)
        @lru_cache(None)
        def local(i,left):
            if left==0 or i==len(x):
                return 0
            score=local(i+1,left)
            for j in range(i+1,len(x)+1):
                if edges and i!=0 and j!=len(x):
                    continue
                score=max(score,sum(x[i:j])-den+local(j,left-1))
            return score
        cap=min(limit,len(w),2 if edges else limit)
        best=[max(best[i-z]+local(0,z) for z in range(min(i,cap)+1)) for i in range(limit+1)]
        local.cache_clear()
    return best[-1]


def verify(words,k,p,den,b,c,normal,inflated):
    assert all(type(x) is int and x>=0 for x in (k,b,c)) and type(den) is int and den>0
    assert type(normal) is int and type(inflated) is int
    if all(v>=0 for v in p):
        prefix=list(accumulate(p,initial=0))
        ends=list(accumulate(map(len,words),initial=0))
        values=[prefix[e]-prefix[s]-den for s,e in zip(ends,ends[1:])]
        loss=sum(sum(heapq.nlargest(q,filter(lambda v:v>0,values))) for q in (b,2*c))
    else:
        loss=extra(words,p,den,b,False)+extra(words,p,den,2*c,True)
    for budget,amount in [(k,normal+c*den+loss),(k+b+2*c,inflated+c*den)]:
        string_price_audit.verify(words,budget,dict(prices=p,scale=den,numerator=amount,lower=-(-amount//den)))
    return -(-normal//den),-(-inflated//den)
