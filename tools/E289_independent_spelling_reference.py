"""Word suffix and successful-prefix reference; no producer kernels imported."""
from collections import defaultdict
from functools import lru_cache
from math import exp
class SpellingReference:
    def __init__(self,units,bound,rules,theta,background):
        self.units=tuple(units);self.bound=bound;self.rules=tuple(tuple(r) for r in rules);self.weights=tuple(exp(t) for t in theta);self.background=float(background)
    @lru_cache(maxsize=None)
    def structure(self,word):
        eligible=tuple(tuple(k for k,(spelling,unit) in enumerate(self.rules) if word[pos:pos+len(spelling)]==spelling) for pos in range(len(word)))
        den=tuple(1+len(self.units)*min(self.bound,len(word)-i)*self.background+sum(self.weights[k] for k in eligible[i]) for i in range(len(word)))
        return eligible,den
    def statistics(self,raw,word):
        n,m=len(word),len(raw);eligible,den=self.structure(word)
        def actions(i,j):
            if i==n or j==m:return ()
            out=[]
            if word[i:i+1]==raw[j:j+1]:out.append((i+1,j+1,None,None,1/den[i]))
            for unit in self.units:
                if raw[j:j+len(unit)]==unit:
                    for k in range(1,min(self.bound,n-i)+1):out.append((i+k,j+len(unit),'BACKGROUND',unit,self.background/den[i]))
            for index in eligible[i]:
                spelling,unit=self.rules[index]
                if raw[j:j+len(unit)]==unit:out.append((i+len(spelling),j+len(unit),'RULE',unit,self.weights[index]/den[i]))
            return out
        @lru_cache(maxsize=None)
        def suffix(i,j):
            if i==n or j==m:return float(i==n and j==m)
            return sum(p*suffix(ni,nj) for ni,nj,kind,unit,p in actions(i,j))
        q=suffix(0,0)
        if not q:return 0.,{},{},{}
        if q<1e-280:raise FloatingPointError('reference mass below declared floor')
        prefix={(0,0):1.};rule=defaultdict(float);background=defaultdict(float)
        for i in range(n):
            for j in range(m):
                value=prefix.get((i,j),0.)
                if not value:continue
                for ni,nj,kind,unit,p in actions(i,j):
                    prefix[ni,nj]=prefix.get((ni,nj),0.)+value*p
                    if kind is not None:
                        mass=value*p*suffix(ni,nj)/q
                        if mass:(rule if kind=='RULE' else background)[unit,word[i:ni]]+=mass
        total={key:rule.get(key,0.)+background.get(key,0.) for key in set(rule)|set(background)}
        return q,total,dict(rule),dict(background)

def qualification():
    from fractions import Fraction as F
    from math import log
    from tools.E288_control_spec import scenarios,WORDS
    from tools.E288_exact_spelling_reference import enumerate_spellings
    checks=0
    for scenario in scenarios():
        reference=SpellingReference(scenario['units'],2,scenario['rules'],[log(float(w)) for w in scenario['weights']],scenario['background'])
        for word in WORDS:
            refs,paths=enumerate_spellings(word,scenario['units'],2,scenario['rules'],scenario['background'],scenario['weights'])
            for raw,(q,c,r,b) in refs.items():
                probability,cc,rr,bb=reference.statistics(raw,word);assert abs(probability-float(q))<1e-10
                for actual,expected in [(cc,c),(rr,r),(bb,b)]:
                    assert set(actual)==set(expected) and all(abs(actual[key]-float(value/q))<1e-10 for key,value in expected.items())
                checks+=1
    return checks
