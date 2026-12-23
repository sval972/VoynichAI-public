"""Complete-word references with exact expected tables and reproducible draws."""
from collections import Counter
from fractions import Fraction
from array import array
from hashlib import sha256
from math import lcm, fsum
import random, sys

MODES=('FREE','FIXED_EDGE')

def _free_expectation(words):
    n=len(words)
    if not n:return Counter()
    F=Counter(a for a,b in words); I=Counter(b for a,b in words); W=Counter(words)
    return Counter({(a,b):Fraction(f*i-W[a,b],n) for a,f in F.items() for b,i in I.items() if f*i-W[a,b]})

def expected_table(lines,mode):
    if mode not in MODES:raise ValueError(mode)
    answer=Counter()
    for words in lines:
        if len(words)<2:continue
        if mode=='FREE': contribution=_free_expectation(words)
        elif len(words)==2:contribution=Counter({(words[0][0],words[1][1]):Fraction(1)})
        else:
            middle=words[1:-1]; contribution=_free_expectation(middle); m=len(middle)
            for a,b in middle:
                contribution[words[0][0],b]+=Fraction(1,m)
                contribution[a,words[-1][1]]+=Fraction(1,m)
        for pair,value in contribution.items():answer[pair]+=value
    if any(v<0 for v in answer.values()):raise ArithmeticError('Negative expectation')
    return {pair:v for pair,v in sorted(answer.items()) if v}

def observed_table(lines):
    pairs=Counter()
    for words in lines:
        for left,right in zip(words,words[1:]):pairs[left[0],right[1]]+=1
    return dict(sorted(pairs.items()))

def dense(pairs,size):
    table=[[0]*size for _ in range(size)]
    for (a,b),n in pairs.items():table[a][b]=n
    return table

def scale_expected(pairs,size):
    denominator=1
    for v in pairs.values():denominator=lcm(denominator,Fraction(v).denominator)
    return dense({pair:int(value*denominator) for pair,value in pairs.items()},size),str(denominator)

def reference_draw(lines,mode,seed):
    if mode not in MODES:raise ValueError(mode)
    rng=random.Random(seed); pairs=Counter(); digest=sha256()
    for words in lines:
        order=list(range(len(words)))
        if mode=='FREE':rng.shuffle(order)
        else:
            interior=order[1:-1];rng.shuffle(interior);order[1:-1]=interior
        encoded=array('I',order); assert encoded.itemsize==4
        if sys.byteorder!='little':encoded.byteswap()
        digest.update(encoded.tobytes())
        for a,b in zip(order,order[1:]):pairs[words[a][0],words[b][1]]+=1
    return dict(sorted(pairs.items())),digest.hexdigest()

def quantile(values,q):
    if not values or not 0<=q<=1:raise ValueError('Nonempty values and valid quantile required')
    ordered=sorted(values); p=q*(len(ordered)-1); i=int(p)
    return ordered[i] if i==len(ordered)-1 else ordered[i]+(p-i)*(ordered[i+1]-ordered[i])

def summarize_draws(observed,draws,tolerance):
    if not draws:raise ValueError('Reference draws required')
    result={}
    for k,value in observed.items():
        values=[r[k] for r in draws]; mean=fsum(values)/len(values)
        upper=sum(v>=value-tolerance for v in values)
        result[k]=dict(observed=value,reference_mean=mean,
            reference_quantiles={str(q):quantile(values,q) for q in (.025,.5,.975)},
            signed_excess=value-mean,upper_count_with_conservative_ties=upper,
            upper_rank_numerator=upper+1,upper_rank_denominator=len(values)+1,
            upper_rank=(upper+1)/(len(values)+1))
    return result
