"""Posterior expected actual consumed spellings for a length-only channel."""
from collections import defaultdict
from math import exp,isfinite
from src.statistics.wildcard_abbreviation_channel import LengthOnlyAbbreviationChannel

class ExpansionCounter:
    def __init__(self,units,bound,theta):
        channel=LengthOnlyAbbreviationChannel(units,bound)
        if len(theta)!=len(channel.markers) or any(not isfinite(t) or abs(t)>40 for t in theta):raise ValueError('bounded finite log weights required')
        self.units,self.bound=channel.units,bound
        self.weights=tuple(exp(t) for t in theta)
        self.den=tuple(1+sum(self.weights[u*bound+k-1] for u in range(len(units)) for k in range(1,r+1)) for r in range(bound+1))

    def statistics(self,raw,word):
        if not isinstance(raw,str) or not isinstance(word,str):raise ValueError('string observation and original required')
        n,m=len(word),len(raw);forward=[[0.]*(m+1) for _ in range(n+1)];forward[0][0]=1.;edges=[]
        matches=[tuple((u,len(unit)) for u,unit in enumerate(self.units) if raw.startswith(unit,j)) for j in range(m)]
        for i in range(n):
            r=min(self.bound,n-i);den=self.den[r]
            for j in range(m):
                value=forward[i][j]
                if not value:continue
                if word[i]==raw[j]:
                    probability=1/den;forward[i+1][j+1]+=value*probability;edges.append((i,j,i+1,j+1,None,probability))
                for u,size in matches[j]:
                    for k in range(1,r+1):
                        probability=self.weights[u*self.bound+k-1]/den
                        forward[i+k][j+size]+=value*probability;edges.append((i,j,i+k,j+size,u,probability))
        q=forward[n][m]
        if not q:
            possible={(0,0)}
            for i in range(n):
                for j in range(m):
                    if (i,j) not in possible:continue
                    if word[i]==raw[j]:possible.add((i+1,j+1))
                    possible.update((i+k,j+size) for u,size in matches[j] for k in range(1,min(self.bound,n-i)+1))
            if (n,m) in possible:raise FloatingPointError('supported word mass underflow; not zero support')
            return dict(probability=0.,spelling_counts={})
        if q<1e-280:raise FloatingPointError('positive word probability below declared precision floor')
        backward=[[0.]*(m+1) for _ in range(n+1)];backward[n][m]=1.
        for i,j,ni,nj,u,p in reversed(edges):backward[i][j]+=p*backward[ni][nj]
        counts=defaultdict(float)
        for i,j,ni,nj,u,p in edges:
            if u is not None:
                mass=forward[i][j]*p*backward[ni][nj]/q
                if mass:counts[self.units[u],word[i:ni]]+=mass
        return dict(probability=q,spelling_counts=dict(counts))
