"""Exact full-count tail projection and shared Gamma positive-polynomial sums."""
import math
import numpy as np
from fractions import Fraction as F
from src.statistics.emission_main_effect import sampler
from src.statistics.productive_q_words import EOS
MODELS=('FULL_PROFILE','EMISSION_MAIN_EFFECT')

def boundary(law,max_k):
    old=sampler(law);g=old.g;a=old.absorb;e0=float(old.first@a[:g,0]);r0=old.first@a[:g,1:];end=a[g:2*g,0];B=a[g:2*g,1:]
    if min(e0,*r0,*end,*B.reshape(-1))<=0 or max(abs(e0+float(r0.sum())-1),float(np.max(np.abs(end+B.sum(axis=1)-1))))>1e-10 or not float(B.sum(axis=1).max())<1:raise ArithmeticError('Original proper word-boundary kernel')
    logs=[None,math.log(e0)];z=float(r0.sum());v=r0/z;scale=math.log(z);correction=0.
    for k in range(2,max_k+1):
        logs.append(scale+math.log(float(v@end)));u=v@B;z=float(u.sum());v=u/z;increment=math.log(z)-correction;updated=scale+increment;correction=(updated-scale)-increment;scale=updated
    return dict(glyphs=list(law.glyphs),e0=e0,r0=r0.tolist(),end=end.tolist(),B=B.tolist(),count_logs=logs,max_query_K=max_k,solve_residual=old.solve_residual,mass_residual=old.mass_residual)

class Projector:
    def __init__(self,law,kernel):
        self.law=law;self.k=kernel;self.gs=tuple(law.glyphs);assert tuple(kernel['glyphs'])==self.gs;self.first=dict(zip(self.gs,kernel['r0']));self.cache={}
    def row(self,h):
        h=tuple(h)
        if h not in self.cache:self.cache[h]={u:math.log(float(p)) for u,p in self.law.row(h).items()}
        return self.cache[h]
    def line(self,G):
        if not 2<=len(G)<=4096 or set(G)-set(self.gs) or len(self.k['count_logs'])<=len(G)+1:raise ValueError('Complete G and all finite compatible count normalizers')
        n=len(G);a=np.full(n,-np.inf);b=a.copy();a[0]=0.;shifts=[math.log(self.first[G[0]])]
        for i,u in enumerate(G[1:],1):
            h0=(' ',G[0]) if i==1 else (G[i-2],G[i-1]);h1=(' ',G[i-1]);r0,r1=self.row(h0),self.row(h1);post=self.row((G[i-1],' '))
            direct=np.logaddexp(a+r0[u],b+r1[u]);space=np.full(n,-np.inf);space[1:]=np.logaddexp(a[:-1]+r0[' '],b[:-1]+r1[' '])+post[u];shift=float(max(direct.max(),space.max()));a,b=direct-shift,space-shift;shifts.append(shift)
        h0=(G[-2],G[-1]);h1=(' ',G[-1]);raw=(np.logaddexp(a+self.row(h0)[EOS],b+self.row(h1)[EOS])+math.fsum(shifts)).tolist();conditional=[raw[K-2]-self.k['count_logs'][K] for K in range(3,n+2)]
        if not all(math.isfinite(x) and x<=1e-8 for x in conditional):raise ArithmeticError('Every compatible conditional G probability')
        return dict(raw_count_coefficients_log=raw,conditional_logs_K3_to_nplus1=conditional,log_poisson_excess_coefficients=[x-math.lgamma(i+1) for i,x in enumerate(conditional)],original_K_supplied=False,max_compatible_K=n+1)

def convolution(left,right):
    left=np.asarray(left);right=np.asarray(right);out=np.full(len(left)+len(right)-1,-np.inf)
    for j,value in enumerate(right):out[j:j+len(left)]=np.logaddexp(out[j:j+len(left)],left+value)
    return out.tolist()

def group_component(lines,mu,budget=lambda:None,progress=lambda x:None):
    beta=2/F(mu);assert beta>0 and lines;poly=[0.]
    for i,line in enumerate(lines):poly=convolution(poly,line);progress(dict(completed_lines=i+1,partial_log_polynomial=poly));budget()
    N=len(lines);moments=[math.lgamma(2+s)+2*math.log(float(beta))-(2+s)*math.log(float(beta+N)) for s in range(len(poly))];terms=[x+y for x,y in zip(poly,moments)];top=max(terms);lp=top+math.log(math.fsum(math.exp(x-top) for x in terms))
    if not math.isfinite(lp) or lp>1e-8:raise ArithmeticError('Complete count-hidden component probability')
    return dict(log_polynomial=poly,gamma_log_moments=moments,gamma_weighted_terms=terms,log_probability=lp,maximum_total_excess=len(poly)-1,line_count=N)
