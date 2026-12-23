"""Independent original-context/scalar suffix count recurrence and RNG replay."""
import math,sys
from functools import lru_cache
from tools.E1124_line_oracle import LineOracle
from tools.E1112_word_oracle import S,END
sys.setrecursionlimit(10000)
def add(xs):
    xs=list(xs);m=max(xs,default=-math.inf)
    return m+math.log(math.fsum(math.exp(x-m) for x in xs)) if math.isfinite(m) else m
class ContextMaskOracle:
    def __init__(self,snapshot,stream,q,law=None):
        self.law=LineOracle(snapshot) if law is None else law;self.stream=tuple(stream);self.q=q;self.n=len(stream)-1;self.start=(S,stream[0])
        if not 0<=q<=self.n or len(stream)+q>4096:raise ValueError('Frozen count/event support')
        @lru_cache(maxsize=None)
        def suffix(i,context,remaining):
            if remaining<0 or remaining>self.n-i:return -math.inf
            if i==self.n:return self.law.rowlog(context)[END] if remaining==0 else -math.inf
            return add(weight+suffix(i+1,new,remaining-cut) for cut,new,weight in self.edges(i,context))
        self.suffix=suffix;self.z=suffix(0,self.start,q)
    def edges(self,i,context):
        u=self.stream[i+1];r=self.law.rowlog(context);return [(0,(context[-1],u),r[u]),(1,(' ',u),r[' ']+self.law.rowlog((context[-1],' '))[u])]
    def sample(self,rng):
        context=self.start;remaining=self.q;cuts=[];terms=[]
        for i in range(self.n):
            edges=self.edges(i,context);weights=[w+self.suffix(i+1,new,remaining-b) for b,new,w in edges];den=add(weights);p0=math.exp(weights[0]-den) if math.isfinite(weights[0]) else 0.;b=int(rng.random()>=p0);cut,context,weight=edges[b];terms.append(weight)
            if cut:cuts.append(i+1);remaining-=1
        assert remaining==0;lp=math.fsum(terms+[self.law.rowlog(context)[END]])-self.z
        return dict(cuts=cuts,conditional_log_probability=lp)
    def direct(self,cuts):
        selected=set(cuts);line=[]
        for i,u in enumerate(self.stream):
            if i in selected:line.append(' ')
            line.append(u)
        return self.law.full_log_probability(line)-self.law.initial[self.stream[0]]-self.z
class GapMaskOracle:
    def __init__(self,probabilities,q):
        self.ps=probabilities;self.q=q;self.n=len(probabilities)
        if not 0<=q<=self.n or self.n+1+q>4096:raise ValueError('Frozen count/event support')
        @lru_cache(maxsize=None)
        def suffix(i,remaining):
            if remaining<0 or remaining>self.n-i:return -math.inf
            if i==self.n:return 0. if remaining==0 else -math.inf
            return add([math.log1p(-probabilities[i])+suffix(i+1,remaining),math.log(probabilities[i])+suffix(i+1,remaining-1)])
        self.suffix=suffix;self.z=suffix(0,q)
    def sample(self,rng):
        cuts=[];remaining=self.q;terms=[]
        for i,p in enumerate(self.ps):
            weights=[math.log1p(-p)+self.suffix(i+1,remaining),math.log(p)+self.suffix(i+1,remaining-1)];den=add(weights);p0=math.exp(weights[0]-den) if math.isfinite(weights[0]) else 0.;b=int(rng.random()>=p0);terms.append(math.log(p) if b else math.log1p(-p))
            if b:cuts.append(i+1);remaining-=1
        assert remaining==0;return dict(cuts=cuts,conditional_log_probability=math.fsum(terms)-self.z)
