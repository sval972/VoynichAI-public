"""Integrated row densities and bounded prefix caches for exact integer counts."""
from collections import defaultdict,Counter
from math import log,fsum
from src.statistics.unconditioned_rows import ALPHA

class RisingDensity:
    def __init__(self,base):self.base=base;self.den=[0.];self.num={}
    @staticmethod
    def extend(a,values,n):
        while len(values)<=n:values.append(values[-1]+log(a+len(values)-1))
        return values[n]
    def moment(self,h,c):
        opts,ps=self.base.row(h);n=sum(c.values());assert set(c)<=set(opts)
        terms=[-self.extend(ALPHA,self.den,n)]
        for u,p in zip(opts,ps):
            k=c.get(u,0)
            if k:
                key=h,u
                if key not in self.num:self.num[key]=[0.]
                terms.append(self.extend(float(ALPHA*p),self.num[key],k))
        return fsum(terms)
    def fixed(self,rows):
        terms=[]
        for h,c in rows.items():
            opts,ps=self.base.row(h);probs=dict(zip(opts,ps));terms.extend(n*log(float(probs[u])) for u,n in c.items())
        return fsum(terms)

def combine(weighted):
    result=defaultdict(Counter)
    for count,weight in weighted:
        assert type(weight)is int and weight>=0
        if not weight:continue
        for h,c in count.items():
            for u,n in c.items():result[h][u]+=n*weight
    return dict(result)

def integrated(engine,rows):return fsum(engine.moment(h,c) for h,c in rows.items())
