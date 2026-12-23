"""E1131 finite-state exact-K conditional spelling, float64 solved harmonics."""
import math
import numpy as np
from src.statistics.eligible_line import FrozenRows
from src.statistics.productive_q_words import START,EOS

class BudgetCensor(Exception):
    def __init__(self,stage,k,prefix=''):self.stage=stage;self.k=k;self.prefix=prefix;super().__init__(stage)
    def record(self):return dict(stage=self.stage,k=self.k,prefix=self.prefix,lambda_draw=getattr(self,'lambda_draw',None),original_partial=True)

class ConditionalWordSampler:
    def __init__(self,snapshot):
        law=FrozenRows(snapshot);gs=tuple(law.glyphs);g=len(gs);av=(START,' ',*gs);first=np.array([float(law.first[u]) for u in gs])
        glyph=np.empty((g+2,g,g));space=np.empty((g+2,g));end=np.empty((g+2,g));jump=np.empty((g,g))
        for i,a in enumerate(av):
            for j,b in enumerate(gs):
                row=law.row((a,b));glyph[i,j]=[float(row[u]) for u in gs];space[i,j]=float(row[' ']);end[i,j]=float(row[EOS])
        for j,b in enumerate(gs):jump[j]=[float(law.row((b,' '))[u]) for u in gs]
        self.setup(gs,first,glyph,space,end,jump)
    def setup(self,gs,first,glyph,space,end,jump):
        self.gs=tuple(gs);self.g=len(gs);g=self.g;self.first=first;self.glyph=glyph;self.space=space;self.end=end;self.jump=jump
        n=(g+2)*g;q=np.zeros((n,n));r=np.empty((n,g))
        for a in range(g+2):
            for b in range(g):
                q[a*g+b,(b+2)*g:(b+3)*g]=glyph[a,b];r[a*g+b]=space[a,b]*jump[b]
        rhs=np.column_stack((end.reshape(-1),r));solved=np.linalg.solve(np.eye(n)-q,rhs)
        self.solve_residual=float(np.max(np.abs(solved-rhs-q@solved)));self.mass_residual=float(np.max(np.abs(solved.sum(axis=1)-1)))
        if min(solved.reshape(-1))<=0 or max(self.solve_residual,self.mass_residual)>1e-11:raise ArithmeticError('Absorption qualification')
        self.absorb=solved;self.q=q;self.r=r;h=solved[:,0].reshape(g+2,g);scale=float(h.max());self.hs=[None,h/scale];self.scales=[None,math.log(scale)];self.cache={};self.max_transition_residual=0.
    def ensure(self,k):
        if type(k)!=int or not 1<=k<=256:raise BudgetCensor('sampled_word_cap',k)
        while len(self.hs)<=k:
            raw=(self.absorb[:,1:]@self.hs[-1][1]).reshape(self.g+2,self.g);scale=float(raw.max())
            if scale<=0 or not np.all(raw>0):raise ArithmeticError('Conditional count support underflow')
            self.hs.append(raw/scale);self.scales.append(self.scales[-1]+math.log(scale))
    def word_log(self,k):
        self.ensure(k);return math.log(float(self.first@self.hs[k][0]))+self.scales[k]
    def cdf(self,key,weights):
        if key not in self.cache:
            total=float(np.sum(weights));den=1. if key[0]=='first' else float(self.hs[key[1]][key[2],key[3]])
            residual=abs(total/den-1) if key[0]!='first' else 0.;self.max_transition_residual=max(self.max_transition_residual,residual)
            if not total>0 or residual>1e-10 or np.any(weights<0):raise ArithmeticError('Conditional transition mass')
            p=weights/total;cdf=np.cumsum(p);cdf[-1]=1.;self.cache[key]=(p,cdf)
        return self.cache[key]
    def pick(self,rng,key,weights):
        p,cdf=self.cdf(key,weights);index=int(np.searchsorted(cdf,rng.random(),side='right'));return index,math.log(float(p[index]))
    def row_weights(self,m,a,b):
        h=self.hs[m];direct=self.glyph[a,b]*h[b+2]
        if m==1:tail=np.array([self.end[a,b]*math.exp(-self.scales[1])])
        else:tail=self.space[a,b]*self.jump[b]*self.hs[m-1][1]*math.exp(self.scales[m-1]-self.scales[m])
        return np.concatenate((direct,tail))
    def sample(self,rng,k,cap=4096):
        self.ensure(k);first=self.first*self.hs[k][0];first/=float(first.sum());b,lp=self.pick(rng,('first',k),first);a=0;out=[self.gs[b]];m=k
        while True:
            key=('row',m,a,b)
            if key in self.cache:
                p,cdf=self.cache[key];index=int(np.searchsorted(cdf,rng.random(),side='right'));term=math.log(float(p[index]))
            else:index,term=self.pick(rng,key,self.row_weights(m,a,b))
            lp+=term
            if index<self.g:event=self.gs[index];na=b+2;nb=index
            elif m==1:return dict(line=''.join(out),k=k,conditional_log_probability=lp)
            else:event=' '+self.gs[index-self.g];na=1;nb=index-self.g;m-=1
            if len(out)+len(event)>cap:raise BudgetCensor('event_cap',k,''.join(out))
            out.extend(event);a,b=na,nb
    def log_probability(self,line,k):
        if len(line.split(' '))!=k or any(not w for w in line.split(' ')):raise ValueError('Complete line with queried K')
        ids={u:i for i,u in enumerate(self.gs)};b=ids[line[0]];a=0;lp=math.log(float(self.first[b]));i=1
        while i<len(line):
            u=line[i]
            if u==' ':
                nb=ids[line[i+1]];lp+=math.log(float(self.space[a,b]))+math.log(float(self.jump[b,nb]));a,b=1,nb;i+=2
            else:
                nb=ids[u];lp+=math.log(float(self.glyph[a,b,nb]));a,b=b+2,nb;i+=1
        return lp+math.log(float(self.end[a,b]))-self.word_log(k)

def fixture_arrays(g=2):
    gs=tuple('abcdefghijklmnopqrstuvxyz')[:g];first=np.full(g,1/g);glyph=np.full((g+2,g,g),.6/g);space=np.full((g+2,g),.3);end=np.full((g+2,g),.1);jump=np.full((g,g),1/g)
    obj=ConditionalWordSampler.__new__(ConditionalWordSampler);obj.setup(gs,first,glyph,space,end,jump);return obj

def draw_k(rng,mu,shared_lambda=None):
    value=float(rng.gamma(2.,mu/2.)) if shared_lambda is None else float(shared_lambda)
    k=3+int(rng.poisson(value))
    if k>256:
        error=BudgetCensor('sampled_word_cap',k);error.lambda_draw=value;raise error
    return value,k
