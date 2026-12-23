"""Finite two-count CONT bridge: original N/K totals given, all content drawn."""
import math
import numpy as np
from src.statistics.productive_q_words import START,EOS

class AmountCensor(Exception):
    def __init__(self,prefix,stage):self.prefix=prefix;self.stage=stage;super().__init__(stage)
    def record(self):return dict(prefix=self.prefix,stage=self.stage,original_partial=True)

class AmountBridge:
    def __init__(self,law,max_glyphs,max_words):
        if not 1<=max_words<=min(64,max_glyphs) or not max_glyphs<=256:raise ValueError('Frozen qualified N/K dimensions')
        self.law=law;self.glyphs=tuple(law.glyphs);self.na=len(self.glyphs)+2;self.ng=len(self.glyphs);self.previous=(START,' ',*self.glyphs);self.maxN=max_glyphs;self.maxK=max_words
        self.pg=np.empty((self.na,self.ng,self.ng));self.ps=np.empty((self.na,self.ng));self.pe=np.empty((self.na,self.ng));self.after=np.array([[float(law.row((b,' '))[u]) for u in self.glyphs] for b in self.glyphs]);self.first=np.array([float(law.first[u]) for u in self.glyphs])
        for a,pa in enumerate(self.previous):
            for b,pb in enumerate(self.glyphs):
                row=law.row((pa,pb));self.pg[a,b]=[float(row[u]) for u in self.glyphs];self.ps[a,b]=float(row[' ']);self.pe[a,b]=float(row[EOS])
        assert np.all(self.pg>0) and np.all(self.ps>0) and np.all(self.pe>0) and np.all(self.after>0) and np.all(self.first>0)
        assert np.all(np.isfinite(self.pg)) and np.max(np.abs(self.pg.sum(axis=2)+self.ps+self.pe-1))<=1e-14 and np.max(np.abs(self.after.sum(axis=1)-1))<=1e-14 and abs(self.first.sum()-1)<=1e-14
        self.F=np.zeros((max_glyphs,max_words,self.na,self.ng));self.F[0,0]=self.pe
        for r in range(1,max_glyphs):
            prev=self.F[r-1];self.F[r]=np.einsum('abu,qbu->qab',self.pg,prev[:,2:,:]);space=np.einsum('bu,qu->qb',self.after,prev[:-1,1,:]);self.F[r,1:]+=self.ps[None,:,:]*space[:,None,:]
            assert np.all(np.isfinite(self.F[r])) and np.all(self.F[r,:min(r,max_words-1)+1]>0) and np.all(self.F[r,min(r+1,max_words):]==0)

    def normalizer(self,N,K):
        if not 1<=K<=min(self.maxK,N) or not 1<=N<=self.maxN or N+K-1>4096:raise ValueError('Provided N/K support/cap')
        z=float(np.sum(self.first*self.F[N-1,K-1,0]));assert math.isfinite(z) and z>0;return z

    @staticmethod
    def draw(rng,weights):
        cdf=np.cumsum(weights);total=float(cdf[-1]);assert total>0 and math.isfinite(total);idx=int(np.searchsorted(cdf,rng.random()*total,side='right'));assert idx<len(weights) and weights[idx]>0
        return idx,total

    def sample(self,rng,N,K):
        prefix='';cuts=[]
        try:
            z=self.normalizer(N,K);weights=self.first*self.F[N-1,K-1,0];assert np.all(weights>0);b,total=self.draw(rng,weights);prefix=self.glyphs[b];raw=[math.log(float(self.first[b]))];trace=[math.log(float(weights[b]))-math.log(total)];mass=abs(total/z-1);r=N-1;q=K-1;a=0
            while r:
                direct=self.pg[a,b]*self.F[r-1,q,b+2];spaced=self.ps[a,b]*self.after[b]*self.F[r-1,q-1,1] if q else np.zeros(self.ng)
                assert np.all(direct>0) if q<r else np.all(direct==0)
                assert np.all(spaced>0) if q else np.all(spaced==0)
                weights=np.concatenate((direct,spaced));i,total=self.draw(rng,weights);mass=max(mass,abs(total/self.F[r,q,a,b]-1));trace.append(math.log(float(weights[i]))-math.log(total));cut=i>=self.ng;u=i%self.ng
                if cut:cuts.append(N-r);prefix+=' ';raw.extend((math.log(float(self.ps[a,b])),math.log(float(self.after[b,u]))));a=1;q-=1
                else:raw.append(math.log(float(self.pg[a,b,u])));a=b+2
                prefix+=self.glyphs[u];b=u;r-=1
            assert q==0;raw.append(math.log(float(self.pe[a,b])));lp=math.fsum(raw)-math.log(z);density=abs(math.fsum(trace)-lp);assert density<=1e-9 and mass<=1e-10;assert len(prefix.replace(' ',''))==N and len(prefix.split(' '))==K
            return dict(line=prefix,provided_glyph_count=N,provided_word_count=K,sampled_cuts=cuts,conditional_log_probability=lp,raw_full_log_probability=math.fsum(raw),normalizer=z,trace_residual=density,max_transition_mass_residual=mass)
        except BaseException as e:
            if isinstance(e,AmountCensor):raise
            raise AmountCensor(prefix,type(e).__name__+': '+str(e)) from e
