"""Finite page edit proposal, exact first-glyph matching, integrated edit rate.

No native study entry point: qualification must precede any use on manuscript.
"""
import math
from collections import Counter
import numpy as np

class EditMemory:
    def __init__(self,alphabet):
        self.alphabet=tuple(alphabet);self.ids={u:i for i,u in enumerate(alphabet)};self.g=len(self.alphabet);self.counts=Counter();self.first_counts=Counter();self.n=0;self.singles=0;self.first=np.zeros(self.g)
        if not self.g or len(self.ids)!=self.g:raise ValueError('Fixed distinct alphabet')
    def score(self,w):
        if not w or set(w)-set(self.ids):raise ValueError('Supported nonempty target')
        if not self.n:return None
        L=len(w);G=self.g;c=self.counts;q=c[w]/4
        for i in range(L):
            for u in self.alphabet:q+=c[w[:i]+u+w[i+1:]]/(4*L*G)
            if L>1:q+=c[w[:i]+w[i+1:]]/(4*L*G)
        for i in range(L+1):
            for u in self.alphabet:q+=c[w[:i]+u+w[i:]]/(4*(L+1))
        first=self.first[self.ids[w[0]]]
        if first<=0 or q<0:raise ArithmeticError('Every first glyph has proposal support')
        return dict(raw_edit_probability=q/self.n,raw_first_probability=float(first/self.n),conditional_remainder_log_probability=math.log(q/first) if q else -math.inf,prior_words=self.n,exact_copy_prior_count=c[w])
    def observe(self,w):
        if not w or set(w)-set(self.ids) or len(w)>4096 or self.n>=100000 or (w not in self.counts and len(self.counts)>=10000):raise ValueError('Frozen memory support/resource bound')
        L=len(w);G=self.g;first=self.ids[w[0]]
        self.first[first]+=.25+.25*(L-1)/L+.25*L/(L+1)
        self.first+=1/(4*L*G)+1/(4*(L+1)*G)
        if L>1:
            self.first[self.ids[w[1]]]+=1/(4*L);self.first[first]+=(L-1)/(4*L)
        self.counts[w]+=1;self.first_counts[w[0]]+=1;self.n+=1;self.singles+=len(w)==1
        expected=self.n-self.singles/4
        if abs(float(self.first.sum())-expected)>1e-8:raise ArithmeticError('Nonempty proposal mass')
    def copy_log(self,w):
        n=self.first_counts[w[0]]
        if not n:return None # base conditional remainder for unsupported first glyph
        return math.log(self.counts[w]/n) if self.counts[w] else -math.inf

def first_log(kernel,w,m,previous=None):
    e=kernel.engine;e.ensure(m);a=0 if previous is None else 1;p=e.first if previous is None else e.jump[kernel.ids[previous]];weights=p*e.hs[m][a];normal=float(weights.sum());value=math.log(float(weights[kernel.ids[w[0]]]/normal))
    if not math.isfinite(value) or value>1e-10:raise ArithmeticError('Proper conditional first-glyph law')
    return value

class IntegratedRate:
    """Normalized Bernstein coefficients of product[(1-w)+w*r_i], Beta(1,1)."""
    def __init__(self):self.logs=np.array([0.]);self.n=0;self.work=0
    def add(self,log_ratio):
        if math.isnan(log_ratio) or log_ratio==math.inf or self.n>=5000:raise ValueError('Finite supported base/dimension bound')
        n=self.n+1;old=self.logs;new=np.full(n+1,-math.inf);new[0]=old[0];new[-1]=old[-1]+log_ratio
        if n>1:
            k=np.arange(1,n);new[1:-1]=np.logaddexp(old[1:]+np.log((n-k)/n),old[:-1]+log_ratio+np.log(k/n))
        self.logs=new;self.n=n;self.work+=n+1
    def log_integral(self):
        top=float(self.logs.max());return top+math.log(float(np.exp(self.logs-top).sum()))-math.log(self.n+1)

CONTRASTS=('EDIT_over_FULL','EDIT_over_COPY','COPY_over_FULL')
def summarize(groups):
    result={}
    for c in CONTRASTS:
        vs=[g['gains_bits'][c]/g['glyphs'] for g in groups];result[c]=dict(mean=math.fsum(vs)/len(vs),negative_groups=sum(v<0 for v in vs),pooled=math.fsum(g['gains_bits'][c] for g in groups)/sum(g['glyphs'] for g in groups))
    return result

def bootstrap(groups,seed):
    ix=np.random.Generator(np.random.PCG64(seed)).integers(0,len(groups),size=(2000,len(groups)));s=summarize(groups);draws={}
    for c in CONTRASTS:
        vs=np.array([g['gains_bits'][c]/g['glyphs'] for g in groups]);ds=vs[ix].mean(axis=1);draws[c]=ds.tolist();s[c].update(low=float(np.quantile(ds,.025)),high=float(np.quantile(ds,.975)))
    return dict(summary=s,indices=ix.tolist(),draws=draws)

def decision(configs):
    if len(configs)!=2:raise ValueError('Both original views')
    if all(c['summary'][m]['mean']>v and c['summary'][m]['low']>0 for c in configs for m,v in [('EDIT_over_FULL',.01),('EDIT_over_COPY',.005)]):return 'FINITE_EDIT_PREDICTIVE_ADVANTAGE'
    if all(c['summary']['COPY_over_FULL']['mean']>.01 and c['summary']['COPY_over_FULL']['low']>0 for c in configs):return 'EXACT_MEMORY_ADVANTAGE_ONLY'
    return 'EDIT_CRITERION_NOT_MET'
