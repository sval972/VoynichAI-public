"""Exact labelled-path spelling reference, independent of producer recurrences."""
from collections import defaultdict
from fractions import Fraction as F
def enumerate_spellings(word,units,bound,rules,background,weights):
    stack=[(0,'',F(1),())];out={};paths=0
    while stack:
        pos,raw,mass,history=stack.pop()
        if pos==len(word):
            if raw not in out:out[raw]=[F(),defaultdict(F),defaultdict(F),defaultdict(F)]
            row=out[raw];row[0]+=mass;paths+=1
            for kind,unit,spelling in history:
                row[1][unit,spelling]+=mass;row[2 if kind=='RULE' else 3][unit,spelling]+=mass
            continue
        remaining=min(bound,len(word)-pos);eligible=[k for k,(spelling,unit) in enumerate(rules) if word[pos:pos+len(spelling)]==spelling];den=1+len(units)*remaining*background+sum(weights[k] for k in eligible)
        stack.append((pos+1,raw+word[pos],mass/den,history))
        for unit in units:
            for length in range(1,remaining+1):stack.append((pos+length,raw+unit,mass*background/den,history+(('BACKGROUND',unit,word[pos:pos+length]),)))
        for k in eligible:
            spelling,unit=rules[k];stack.append((pos+len(spelling),raw+unit,mass*weights[k]/den,history+(('RULE',unit,spelling),)))
    return out,paths
