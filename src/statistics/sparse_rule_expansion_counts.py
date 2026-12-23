"""Actual consumed-spelling moments; distinct words must not share these counts."""
from collections import defaultdict
from math import exp,isfinite
from src.statistics.sparse_spelling_rule_channel import SparseSpellingRuleChannel
from src.statistics.wildcard_abbreviation_channel import FiniteLexiconInverse

class SparseExpansionCounter:
    def __init__(self,units,bound,rules,theta,background):
        self.channel=SparseSpellingRuleChannel(units,bound,rules,background)
        if len(theta)!=len(rules) or any(not isfinite(t) or abs(t)>40 for t in theta):raise ValueError('finite bounded rule weights required')
        self.weights=tuple(exp(t) for t in theta)
    def statistics(self,raw,word):
        if not isinstance(raw,str) or not isinstance(word,str):raise ValueError('string inputs required')
        c=self.channel;n,m=len(word),len(raw);forward=[[0.]*(m+1) for _ in range(n+1)];forward[0][0]=1.;edges=[]
        matches=[tuple((u,unit) for u,unit in enumerate(c.units) if raw.startswith(unit,j)) for j in range(m)]
        available=c.availability(word)
        for i in range(n):
            remaining=min(c.bound,n-i);mask=available[i];den=c.base[remaining]+sum(self.weights[k] for k in mask)
            for j in range(m):
                f=forward[i][j]
                if not f:continue
                if word[i]==raw[j]:
                    p=1/den;forward[i+1][j+1]+=f*p;edges.append((i,j,i+1,j+1,None,None,p))
                for u,unit in matches[j]:
                    for length in range(1,remaining+1):
                        p=c.background/den;forward[i+length][j+len(unit)]+=f*p;edges.append((i,j,i+length,j+len(unit),'BACKGROUND',unit,p))
                for k in mask:
                    spelling,unit=c.rules[k]
                    if raw.startswith(unit,j):
                        p=self.weights[k]/den;forward[i+len(spelling)][j+len(unit)]+=f*p;edges.append((i,j,i+len(spelling),j+len(unit),'RULE',unit,p))
        q=forward[n][m]
        if not q:
            supported=FiniteLexiconInverse([word],c.units,c.bound,max_states=max(150000,(n+1)*(m+1)),max_candidates=1).candidates(raw)[0]
            if supported:raise FloatingPointError('supported spelling-count mass underflow')
            return dict(probability=0.,spelling_counts={},rule_spelling_counts={},background_spelling_counts={})
        if q<1e-280:raise FloatingPointError('positive spelling-count mass below declared floor')
        back=[[0.]*(m+1) for _ in range(n+1)];back[n][m]=1.
        for i,j,ni,nj,kind,unit,p in reversed(edges):back[i][j]+=p*back[ni][nj]
        rule=defaultdict(float);background=defaultdict(float)
        for i,j,ni,nj,kind,unit,p in edges:
            if kind is None:continue
            mass=forward[i][j]*p*back[ni][nj]/q
            if mass:(rule if kind=='RULE' else background)[unit,word[i:ni]]+=mass
        total={key:rule.get(key,0.)+background.get(key,0.) for key in set(rule)|set(background)}
        return dict(probability=q,spelling_counts=total,rule_spelling_counts=dict(rule),background_spelling_counts=dict(background))
