"""Independent reverse cut polynomial, rational rows and scalar bootstrap."""
import math
import numpy as np
from tools.E1112_word_oracle import S,END

def add(a,b):
    m=np.maximum(a,b);shift=np.where(np.isfinite(m),m,0.)
    with np.errstate(divide='ignore'):return np.log(np.exp(a-shift)+np.exp(b-shift))+shift

class Projector:
    def __init__(self,law):self.law=law;self.gs=tuple(law.glyphs);self.logs={}
    def weights(self,h):
        h=tuple(h)
        if h not in self.logs:self.logs[h]={u:math.log(float(p)) for u,p in self.law.row(h).items()}
        return self.logs[h]
    def score(self,G,K,count_log):
        if not G or any(x not in self.gs for x in G) or type(K)is not int or not 1<=K<=min(64,len(G)) or not math.isfinite(count_log) or count_log>=0:raise ValueError('Invalid projected record')
        def context(i,a):return (S,G[0]) if i==0 else ((' ',G[i]) if a else (G[i-1],G[i]))
        beta=np.full((2,K),-np.inf)
        for a in (0,1):beta[a,0]=self.weights(context(len(G)-1,a))[END]
        for i in range(len(G)-2,-1,-1):
            nxt=np.full((2,K),-np.inf);after=self.weights((G[i],' '))[G[i+1]]
            for a in (0,1):
                row=self.weights(context(i,a));direct=row[G[i+1]]+beta[0];space=np.full(K,-np.inf);space[1:]=row[' ']+after+beta[1,:-1];nxt[a]=add(direct,space)
            beta=nxt
        initial=math.log(float(self.law.first[G[0]]));coeff=(beta[0]+initial).tolist()
        # Distinct explicit complete-event traversal for the fixed admissible mask.
        events=[]
        for i,u in enumerate(G):
            if 0<i<K:events.append(' ')
            events.append(u)
        state=(S,events[0]);terms=[initial]
        for u in [*events[1:],END]:terms.append(self.weights(state)[u]);state=(state[-1],u)
        path=math.fsum(terms);raw=coeff[-1];conditional=raw-count_log
        if max(coeff)>1e-8 or conditional>1e-8 or not all(map(math.isfinite,coeff)) or path>raw+1e-8:raise ArithmeticError('Reverse projected law/path')
        return dict(count_coefficients_log=coeff,raw_G_K_log_probability=raw,original_K_log_probability=count_log,conditional_G_log_probability=conditional,fixed_first_gaps_path_log=path,path_log_gap=raw-path)

def bootstrap(groups,seed):
    rng=np.random.Generator(np.random.PCG64(seed));indices=rng.integers(0,len(groups),size=(2000,len(groups))).tolist();values=[g['gain_bits']/g['glyphs'] for g in groups];draws=[math.fsum(values[i] for i in row)/len(row) for row in indices];order=sorted(draws)
    def quantile(q):
        x=q*(len(order)-1);a=int(x);b=min(a+1,len(order)-1);return order[a]+(x-a)*(order[b]-order[a])
    return dict(indices=indices,draws=draws,summary=dict(mean=math.fsum(values)/len(values),low=quantile(.025),high=quantile(.975),negative_groups=sum(v<0 for v in values),pooled=math.fsum(g['gain_bits'] for g in groups)/sum(g['glyphs'] for g in groups)))
