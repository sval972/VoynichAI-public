from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
UNITS=('x','xy');BOUND=2
WEIGHTS=((F(1,4),F(1,8),F(1,5),F(1,10)),(F(2),F(3),F(1,2),F(1,3)))
PRIOR=(('a',F(1,4)),('b',F(1,4)),('aa',F(1,8)),('ab',F(1,8)),('ba',F(1,8)),('bb',F(1,8)))

def originals():return tuple(''.join(s) for n in range(6) for s in product('ab',repeat=n))

def paths(word,weights,units=UNITS,bound=BOUND):
    actions=tuple((u,n) for u in units for n in range(1,bound+1));result=[]
    def walk(i,raw,p,visits,selected):
        if i==len(word):result.append(dict(raw=raw,mass=p,masks=dict(visits),chosen=tuple(selected)));return
        mask=tuple(k for k,(u,n) in enumerate(actions) if i+n<=len(word));den=F(1)+sum((weights[k] for k in mask),F());mm=visits.copy();mm[mask]+=1
        walk(i+1,raw+word[i],p/den,mm,selected)
        for k in mask:
            unit,n=actions[k];cc=list(selected);cc[k]+=1;walk(i+n,raw+unit,p*weights[k]/den,mm,cc)
    walk(0,'',F(1),Counter(),[0]*len(actions));return result

def expected_observations():
    counts=defaultdict(F)
    for word,p in PRIOR:
        for path in paths(word,WEIGHTS[0]):counts[path['raw']]+=1000*p*path['mass']
    assert sum(counts.values(),F())==1000
    return tuple((raw,n,PRIOR) for raw,n in sorted(counts.items()))
