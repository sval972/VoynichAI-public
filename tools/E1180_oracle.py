"""Independent old forward word absorption, reverse counts and balanced product."""
import math
import numpy as np
from fractions import Fraction as F
from tools.E1128_count_oracle import CountOracle
from tools.E1149_oracle import engine as tilt_engine
from tools.E1112_word_oracle import END

def boundary(snapshot,bias,max_k,deadline=None):
    r=(CountOracle(snapshot) if bias is None else tilt_engine(snapshot,bias,deadline).rows).absorb(deadline)
    return dict(glyphs=list(r.gs),e0=r.t0,r0=r.r0.tolist(),end=r.t.tolist(),B=r.B.tolist(),count_logs=r.word_logs(max_k),max_query_K=max_k,absorption=r.absorption)

def add(a,b):
    m=np.maximum(a,b);shift=np.where(np.isfinite(m),m,0.)
    with np.errstate(divide='ignore'):return np.log(np.exp(a-shift)+np.exp(b-shift))+shift

class Projector:
    def __init__(self,law,kernel):self.law=law;self.kernel=kernel;self.gs=tuple(law.glyphs);self.initial=dict(zip(self.gs,kernel['r0']));self.cache={}
    def weights(self,h):
        h=tuple(h)
        if h not in self.cache:self.cache[h]={u:math.log(float(p)) for u,p in self.law.row(h).items()}
        return self.cache[h]
    def line(self,G):
        n=len(G)
        if n<2 or n>4096 or any(x not in self.gs for x in G) or len(self.kernel['count_logs'])<n+2:raise ValueError('Whole visible G and uncapped compatible counts')
        def context(i,a):return (' ',G[0]) if i==0 else ((' ',G[i]) if a else (G[i-1],G[i]))
        beta=np.full((2,n),-np.inf)
        for a in (0,1):beta[a,0]=self.weights(context(n-1,a))[END]
        shift=float(beta.max());beta-=shift;scales=[shift]
        for i in range(n-2,-1,-1):
            nxt=np.full((2,n),-np.inf);post=self.weights((G[i],' '))[G[i+1]]
            for a in (0,1):
                r=self.weights(context(i,a));space=np.full(n,-np.inf);space[1:]=r[' ']+post+beta[1,:-1];nxt[a]=add(r[G[i+1]]+beta[0],space)
            shift=float(nxt.max());beta=nxt-shift;scales.append(shift)
        raw=(beta[0]+math.fsum([math.log(self.initial[G[0]]),*scales])).tolist();conditional=[raw[k-2]-self.kernel['count_logs'][k] for k in range(3,n+2)];assert all(math.isfinite(x) and x<=1e-8 for x in conditional)
        return dict(raw_count_coefficients_log=raw,conditional_logs_K3_to_nplus1=conditional,log_poisson_excess_coefficients=[x-math.lgamma(k+1) for k,x in enumerate(conditional)],original_K_supplied=False,max_compatible_K=n+1)

def convolution(a,b):
    a=np.asarray(a);b=np.asarray(b);out=[]
    for s in range(len(a)+len(b)-1):
        lo=max(0,s-len(b)+1);hi=min(len(a)-1,s);values=a[lo:hi+1]+b[s-hi:s-lo+1][::-1];m=float(values.max())
        out.append(m+math.log(float(np.exp(values-m).sum())) if math.isfinite(m) else -math.inf)
    return out

def group_component(lines,mu,budget=lambda:None,progress=lambda x:None):
    assert lines and F(mu)>0;level=[list(x) for x in lines]
    while len(level)>1:
        next_level=[]
        for j in range(0,len(level),2):next_level.append(level[j] if j+1==len(level) else convolution(level[j],level[j+1]));budget();progress(dict(current_balanced_level=next_level))
        level=next_level
    coefficients=level[0];N=len(lines);rate=F(2)/F(mu);weights=[]
    for S in range(len(coefficients)):weights.append(math.lgamma(S+2)+2*math.log(float(rate))-(S+2)*math.log(float(rate+N)))
    terms=[x+y for x,y in zip(coefficients,weights)];top=max(terms);value=top+math.log(math.fsum(math.exp(x-top) for x in terms));assert math.isfinite(value) and value<=1e-8
    return dict(log_polynomial=coefficients,gamma_log_moments=weights,gamma_weighted_terms=terms,log_probability=value,maximum_total_excess=len(coefficients)-1,line_count=N)
