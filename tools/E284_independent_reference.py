"""Exhaustive expansion-labelled paths for short source-free qualification."""
from fractions import Fraction as F
from collections import defaultdict

def enumerate_expansion_paths(word,units,weights,bound=2):
    stack=[(0,'',F(1),())];out={};paths=0
    while stack:
        i,raw,p,labels=stack.pop()
        if i==len(word):
            if raw not in out:out[raw]=[F(),defaultdict(F)]
            out[raw][0]+=p;paths+=1
            for key in labels:out[raw][1][key]+=p
            continue
        active=[(u,k) for u in range(len(units)) for k in range(1,min(bound,len(word)-i)+1)]
        den=1+sum(weights[u*bound+k-1] for u,k in active)
        stack.append((i+1,raw+word[i],p/den,labels))
        for u,k in active:stack.append((i+k,raw+units[u],p*weights[u*bound+k-1]/den,labels+((units[u],word[i:i+k]),)))
    return out,paths
