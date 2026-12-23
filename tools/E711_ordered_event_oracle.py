"""Independent ordered-position events and without-replacement category choices."""
from collections import Counter
from fractions import Fraction
from itertools import product

def score_order(sequence,endpoints=None):
    flags=[(int(c in (2,3)),int(c in (1,3))) for c in sequence]
    if endpoints is not None:flags=[(endpoints[0],0)]+flags+[(0,endpoints[1])]
    return sum(flags[i][0]*flags[i+1][1] for i in range(len(flags)-1))

def histogram_moments(hist):
    N=sum(hist.values());mean=sum((Fraction(t*n,N) for t,n in hist.items()),Fraction(0));second=sum((Fraction(t*t*n,N) for t,n in hist.items()),Fraction(0))
    return dict(mean=mean,second_moment=second,variance=second-mean*mean)

def event_moments(counts,endpoints=None):
    m=sum(counts);fixed={} if endpoints is None else {0:(endpoints[0],0),m+1:(0,endpoints[1])};N=m if endpoints is None else m+2;edges=[(i,i+1) for i in range(N-1)]
    def pattern(selected):
        requirements={}
        for a,b in selected:requirements[a]=requirements.get(a,0)|1;requirements[b]=requirements.get(b,0)|2
        random=[]
        for p,mask in requirements.items():
            if p in fixed:
                a,b=fixed[p]
                if (mask&1 and not a) or (mask&2 and not b):return None
            else:random.append(mask)
        return tuple(sorted(random))
    cache={None:Fraction(0),():Fraction(1)}
    def probability(p):
        if p in cache:return cache[p]
        options=[[c for c in range(4) if (not(mask&1) or c in (2,3)) and (not(mask&2) or c in (1,3))] for mask in p];weight=0
        for cats in product(*options):
            left=list(counts);ways=1
            for c in cats:ways*=left[c];left[c]-=1
            if min(left)>=0:weight+=ways
        denom=1
        for k in range(len(p)):denom*=m-k
        cache[p]=Fraction(weight,denom);return cache[p]
    linear=Counter(pattern([edge]) for edge in edges);square=Counter()
    for i,a in enumerate(edges):
        for j in range(i,len(edges)):square[pattern([a,edges[j]])]+=1 if i==j else 2
    mean=sum((n*probability(p) for p,n in linear.items()),Fraction(0));second=sum((n*probability(p) for p,n in square.items()),Fraction(0))
    return dict(mean=mean,second_moment=second,variance=second-mean*mean)

def convolve(histograms):
    result={0:1}
    for hist in histograms:
        next={}
        for a,n in result.items():
            for b,m in hist.items():next[a+b]=next.get(a+b,0)+n*m
        result=next
    return result
