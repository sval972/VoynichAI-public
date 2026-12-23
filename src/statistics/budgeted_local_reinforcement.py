"""Proper operational Doob-budget writer, no supplied prefix or updated raw law."""
import math
import numpy as np
from src.statistics.word_budget_sampling import BudgetCensor
ALPHA=20.;MODES=('LINE','WORD')

class Memory:
    def __init__(self,g,mode):
        if mode not in MODES:raise ValueError('Exactly LINE or WORD')
        self.g=g;self.mode=mode;self.counts={};self.totals={};self.max_mass=0.;self.max_branch=0.
    def block(self,out,base,sl,key):
        n=self.totals.get(key,0)
        if n:
            total=float(base[sl].sum());out[sl]=(ALPHA*base[sl]+total*self.counts[key])/(ALPHA+n)
            self.max_branch=max(self.max_branch,abs(float(out[sl].sum())-total))
    def probabilities(self,base,m,a,b):
        out=base.copy();self.block(out,base,slice(0,self.g),(a,b))
        if m>1 and self.mode=='LINE':self.block(out,base,slice(self.g,None),(self.g+2,b))
        self.max_mass=max(self.max_mass,abs(float(out.sum())-1.))
        if self.max_mass>1e-10 or self.max_branch>1e-10 or not np.all(out>0):raise ArithmeticError('Normalized supported urn event row')
        return out
    def increment(self,key,j):
        if key not in self.counts:self.counts[key]=np.zeros(self.g);self.totals[key]=0
        self.counts[key][j]+=1;self.totals[key]+=1
    def observe(self,index,m,a,b):
        if index<self.g:self.increment((a,b),index)
        elif m>1:
            if self.mode=='WORD':self.counts.clear();self.totals.clear()
            self.increment((self.g+2,b),index-self.g)

class Writer:
    def __init__(self,engine,mode):
        if mode not in MODES:raise ValueError('Exactly LINE or WORD')
        self.e=engine;self.mode=mode;self.g=engine.g;self.gs=tuple(engine.gs);self.ids={u:i for i,u in enumerate(self.gs)}
    def base(self,m,a,b):
        key=('row',m,a,b)
        if key not in self.e.cache:self.e.cdf(key,self.e.row_weights(m,a,b))
        return self.e.cache[key][0]
    def score(self,line,k):return self.walk(k,line=line)
    def sample(self,rng,k,cap=4096):return self.walk(k,rng=rng,cap=cap)
    def walk(self,k,line=None,rng=None,cap=4096):
        if type(cap)is not int or not 1<=cap<=4096:raise ValueError('Bounded emitted-character cap')
        self.e.ensure(k)
        if line is not None:
            if not isinstance(line,str) or len(line)>cap or len(line.split(' '))!=k or any(not w for w in line.split(' ')) or set(line)-set(self.gs)-{' '}:raise ValueError('Complete supported line with original K')
        p=self.e.first*self.e.hs[k][0];p=p/float(p.sum())
        if line is None:
            cdf=np.cumsum(p);cdf[-1]=1.;b=int(np.searchsorted(cdf,rng.random(),side='right'))
        else:b=self.ids[line[0]]
        total=math.log(float(p[b]));a=0;m=k;i=1;out=[self.gs[b]];mem=Memory(self.g,self.mode);events=1
        while True:
            ps=mem.probabilities(self.base(m,a,b),m,a,b)
            if line is None:
                cdf=np.cumsum(ps);cdf[-1]=1.;j=int(np.searchsorted(cdf,rng.random(),side='right'))
            elif i==len(line):
                if m!=1:raise ValueError('Original K/end geometry')
                j=self.g
            elif line[i]==' ':j=self.g+self.ids[line[i+1]]
            else:j=self.ids[line[i]]
            total+=math.log(float(ps[j]));events+=1;mem.observe(j,m,a,b)
            if j<self.g:event=self.gs[j];na=b+2;nb=j;i+=1
            elif m==1:
                text=''.join(out)
                if line is not None:assert text==line
                return dict(line=text,k=k,conditional_log_probability=total,events=events,max_row_mass_residual=mem.max_mass,max_branch_mass_residual=mem.max_branch)
            else:event=' '+self.gs[j-self.g];na=1;nb=j-self.g;m-=1;i+=2
            if len(out)+len(event)>cap:raise BudgetCensor('reinforced_event_cap',k,''.join(out))
            out.extend(event);a,b=na,nb
