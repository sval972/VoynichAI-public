"""Exact complete-G likelihood given K; forward cut-count polynomial."""
import math
import numpy as np
from src.statistics.productive_q_words import START,EOS
MODELS=('FULL_PROFILE','EMISSION_MAIN_EFFECT')

class Projector:
    def __init__(self,law):
        self.law=law;self.gs=tuple(law.glyphs);self.first={u:math.log(float(p)) for u,p in law.first.items()};self.cache={}
    def row(self,h):
        h=tuple(h)
        if h not in self.cache:self.cache[h]={u:math.log(float(p)) for u,p in self.law.row(h).items()}
        return self.cache[h]
    def score(self,G,K,count_log):
        if not G or set(G)-set(self.gs) or type(K)is not int or not 1<=K<=min(64,len(G)) or not math.isfinite(count_log) or count_log>=0:raise ValueError('Complete supported G and original K/count law')
        a=np.full(K,-np.inf);b=a.copy();a[0]=self.first[G[0]];path=self.first[G[0]];pathctx=(START,G[0])
        for i,u in enumerate(G[1:],1):
            h0=(START,G[0]) if i==1 else (G[i-2],G[i-1]);h1=(START,G[0]) if i==1 else (' ',G[i-1])
            r0,r1=self.row(h0),self.row(h1);post=self.row((G[i-1],' '))
            direct=np.logaddexp(a+r0[u],b+r1[u]);spaced=np.full(K,-np.inf)
            spaced[1:]=np.logaddexp(a[:-1]+r0[' '],b[:-1]+r1[' '])+post[u]
            a,b=direct,spaced
            if i<K:path+=self.row(pathctx)[' '];pathctx=(pathctx[-1],' ')
            path+=self.row(pathctx)[u];pathctx=(pathctx[-1],u)
        h0=(START,G[0]) if len(G)==1 else (G[-2],G[-1]);h1=(START,G[0]) if len(G)==1 else (' ',G[-1])
        coeff=np.logaddexp(a+self.row(h0)[EOS],b+self.row(h1)[EOS]).tolist();path+=self.row(pathctx)[EOS];raw=coeff[K-1];conditional=raw-count_log
        if not all(math.isfinite(x) for x in coeff) or raw>1e-8 or conditional>1e-8 or path>raw+1e-8:raise ArithmeticError('Projected probability/path bound')
        return dict(count_coefficients_log=coeff,raw_G_K_log_probability=raw,original_K_log_probability=count_log,conditional_G_log_probability=conditional,fixed_first_gaps_path_log=path,path_log_gap=raw-path)

def bootstrap(groups,seed):
    rng=np.random.Generator(np.random.PCG64(seed));ix=rng.integers(0,len(groups),size=(2000,len(groups)));v=np.array([g['gain_bits']/g['glyphs'] for g in groups]);draws=v[ix].mean(axis=1)
    return dict(indices=ix.tolist(),draws=draws.tolist(),summary=dict(mean=float(v.mean()),low=float(np.quantile(draws,.025)),high=float(np.quantile(draws,.975)),negative_groups=int(np.sum(v<0)),pooled=math.fsum(g['gain_bits'] for g in groups)/sum(g['glyphs'] for g in groups)))

def decision(summaries):
    assert len(summaries)==2
    if all(s['mean']>.005 and s['low']>0 for s in summaries):return 'CONTEXT_ADVANTAGE_WITH_HIDDEN_SPACES'
    if all(s['mean']<-.005 and s['high']<0 for s in summaries):return 'EMISSION_ADVANTAGE_WITH_HIDDEN_SPACES'
    return 'UNRESOLVED_WITH_HIDDEN_SPACES'
