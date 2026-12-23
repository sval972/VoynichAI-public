"""Independent context-index reductions and original-row two-count replay."""
import math
import numpy as np
from tools.E1112_word_oracle import S,END

class ContextAmountOracle:
    def __init__(self,law,maxN,maxK):
        assert 1<=maxK<=min(64,maxN) and maxN<=256;self.law=law;self.glyphs=tuple(law.glyphs);self.maxN=maxN;self.maxK=maxK;self.contexts=[(a,b) for b in self.glyphs for a in (S,' ',*self.glyphs)];self.index={h:i for i,h in enumerate(self.contexts)};self.spaces=[self.index[' ',u] for u in self.glyphs];self.table=np.zeros((maxN,maxK,len(self.contexts)));self.base={};self.last={};self.after={};self.next={}
        for i,h in enumerate(self.contexts):
            row=law.row(h);self.base[h]=np.array([float(row[u]) for u in self.glyphs]);self.last[h]=(float(row[' ']),float(row[END]));self.after[h]=np.array([float(law.row((h[-1],' '))[u]) for u in self.glyphs]);self.next[h]=[self.index[h[-1],u] for u in self.glyphs];self.table[0,0,i]=float(row[END])
        for r in range(1,maxN):
            previous=self.table[r-1]
            for i,h in enumerate(self.contexts):
                self.table[r,:,i]=(previous[:,self.next[h]]*self.base[h]).sum(axis=1)
                self.table[r,1:,i]+=self.last[h][0]*(previous[:-1,self.spaces]*self.after[h]).sum(axis=1)
            assert np.all(self.table[r,:min(r,maxK-1)+1]>0) and np.all(self.table[r,min(r+1,maxK):]==0) and np.all(np.isfinite(self.table[r]))

    def normalizer(self,N,K):
        assert 1<=K<=min(self.maxK,N) and N<=self.maxN and N+K-1<=4096
        return math.fsum(float(self.law.first[u])*self.table[N-1,K-1,self.index[S,u]] for u in self.glyphs)

    @staticmethod
    def select(rng,weights):
        running=[];s=0.
        for w in weights:s+=float(w);running.append(s)
        target=rng.random()*s;i=next(i for i,v in enumerate(running) if target<v);assert weights[i]>0
        return i

    def sample(self,rng,N,K):
        weights=[float(self.law.first[u])*self.table[N-1,K-1,self.index[S,u]] for u in self.glyphs];j=self.select(rng,weights);line=self.glyphs[j];context=(S,line[0]);r=N-1;q=K-1;cuts=[]
        while r:
            row=self.law.row(context);direct=[float(row[u])*self.table[r-1,q,self.index[context[-1],u]] for u in self.glyphs]
            after=self.law.row((context[-1],' '));spaced=[float(row[' '])*float(after[u])*self.table[r-1,q-1,self.index[' ',u]] if q else 0. for u in self.glyphs];i=self.select(rng,direct+spaced);cut=i>=len(self.glyphs);u=self.glyphs[i%len(self.glyphs)]
            if cut:line+=' ';cuts.append(N-r);q-=1;context=(' ',u)
            else:context=(context[-1],u)
            line+=u;r-=1
        assert q==0;z=self.normalizer(N,K);lp=self.direct(line)-math.log(z)
        return dict(line=line,sampled_cuts=cuts,normalizer=z,conditional_log_probability=lp)

    def direct(self,line):
        context=(S,line[0]);terms=[math.log(float(self.law.first[line[0]]))]
        for u in [*line[1:],END]:terms.append(math.log(float(self.law.row(context)[u])));context=(context[-1],u)
        return math.fsum(terms)
