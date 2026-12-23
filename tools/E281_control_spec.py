from fractions import Fraction as F
from itertools import product
from collections import defaultdict
CASES=(('x','xy'),('a','aa'),('ü','xy'))
WEIGHTS=((F(1,4),F(1,8),F(1,5),F(1,10)),(F(2),F(3),F(1,2),F(1,3)))
WORDS=sorted(''.join(x) for n in range(5) for x in product('ab',repeat=n))
PRIOR=tuple((w,F(i+1,496)) for i,w in enumerate(WORDS))
FIT_PRIOR=(('a',F(1,4)),('b',F(1,4)),('aa',F(1,8)),('ab',F(1,8)),('ba',F(1,8)),('bb',F(1,8)))

def outputs(word,units,weights):
    pending=[(0,'',F(1))]; result=defaultdict(F)
    while pending:
        i,raw,p=pending.pop()
        if i==len(word):result[raw]+=p;continue
        active=[k for k in range(4) if i+(k%2+1)<=len(word)]
        den=1+sum(weights[k] for k in active)
        pending.append((i+1,raw+word[i],p/den))
        for k in active:pending.append((i+k%2+1,raw+units[k//2],p*weights[k]/den))
    return dict(result)
