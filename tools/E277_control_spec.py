from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product
MARKERS=(('MARKED','aa','x'),('MARKED','ab','x'),('MARKED','a','z'))
PRIOR=tuple((w,F(n,12)) for w,n in [('a',1),('b',1),('aa',2),('ab',2),('aab',2),('aba',2),('abab',2)])
WEIGHTS=((F(2),F(1,2),F(3)),(F(1,3),F(4),F(1,2)))

def paths(markers,word,weights):
    result=[]
    def rec(i,raw,mass,masks,chosen):
        if i==len(word):result.append(dict(raw=raw,mass=mass,masks=dict(masks),chosen=tuple(chosen)));return
        active=tuple(k for k,e in enumerate(markers) if word.startswith(e[1],i));den=F(1)+sum((weights[k] for k in active),F())
        m=masks.copy();m[active]+=1
        rec(i+1,raw+word[i],mass/den,m,chosen)
        for k in active:
            e=markers[k];c=list(chosen);c[k]+=1;rec(i+len(e[1]),raw+e[2],mass*weights[k]/den,m,c)
    rec(0,'',F(1),Counter(),[0]*len(markers));return result

def dataset():
    counts=defaultdict(F)
    for word,p in PRIOR:
        for path in paths(MARKERS,word,WEIGHTS[0]):counts[path['raw']]+=1000*p*path['mass']
    assert sum(counts.values(),F())==1000
    return tuple((raw,n,PRIOR) for raw,n in sorted(counts.items()))

def words():return tuple(''.join(s) for n in range(6) for s in product('ab',repeat=n))
