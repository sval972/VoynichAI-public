"""Independent original rows, backward Neumann harmonics and complete replay."""
import math,time
import numpy as np
from tools.E1128_count_oracle import CountOracle

class SamplingOracle:
    def __init__(self,snapshot,deadline=None):
        self.rows=CountOracle(snapshot);self.g=self.rows.n;self.gs=self.rows.gs;self.hs=[None];self.scales=[None];self.cache={};self.deadline=deadline;self.max_tail=0.;self.max_iterations=0
    def ensure(self,k):
        if not 1<=k<=256:raise ValueError('Frozen countcap')
        while len(self.hs)<=k:
            m=len(self.hs);r=self.rows
            rhs=r.end if m==1 else r.space*(r.post@self.hs[-1][1])[None,:]
            value=np.zeros_like(rhs);contract=float(np.max(r.glyph.sum(axis=2)))
            assert 0<contract<1
            for step in range(10000):
                new=rhs+np.einsum('abu,bu->ab',r.glyph,value[2:]);tail=float(np.max(np.abs(new-value)))/(1-contract);value=new
                if self.deadline is not None and step%25==0 and time.monotonic()>self.deadline:raise TimeoutError('Audit phasecap')
                if tail<=1e-14*float(rhs.max()):break
            else:raise ArithmeticError('Original Neumann iteration cap')
            self.max_tail=max(self.max_tail,tail);self.max_iterations=max(self.max_iterations,step+1);scale=float(value.max());assert np.all(value>0)
            self.hs.append(value/scale);self.scales.append(math.log(scale)+(0 if m==1 else self.scales[-1]))
    def word_log(self,k):
        self.ensure(k);return math.log(float(self.rows.first@self.hs[k][0]))+self.scales[k]
    def probabilities(self,m,a,b):
        key=(m,a,b)
        if key not in self.cache:
            r=self.rows;values=[r.glyph[a,b,j]*self.hs[m][b+2,j] for j in range(self.g)]
            if m==1:values.append(r.end[a,b]*math.exp(-self.scales[1]))
            else:values.extend(r.space[a,b]*r.post[b,j]*self.hs[m-1][1,j]*math.exp(self.scales[m-1]-self.scales[m]) for j in range(self.g))
            total=math.fsum(values);assert abs(total/self.hs[m][a,b]-1)<=1e-10
            self.cache[key]=np.array(values)/total
        return self.cache[key]
    def choose(self,rng,ps):
        cdf=np.cumsum(ps);cdf[-1]=1.;return int(np.searchsorted(cdf,rng.random(),side='right'))
    def sample(self,rng,k):
        self.ensure(k);p=self.rows.first*self.hs[k][0];p/=p.sum();b=self.choose(rng,p);a=0;out=[self.gs[b]];lp=math.log(float(p[b]));m=k
        while True:
            ps=self.probabilities(m,a,b);i=self.choose(rng,ps);lp+=math.log(float(ps[i]))
            if i<self.g:out.append(self.gs[i]);a,b=b+2,i
            elif m==1:return dict(line=''.join(out),k=k,conditional_log_probability=lp)
            else:out.extend([' ',self.gs[i-self.g]]);a,b=1,i-self.g;m-=1
            if len(out)>4096:raise ArithmeticError('Original eventcap')
    def direct(self,line,k):
        r=self.rows;ids={u:i for i,u in enumerate(self.gs)};b=ids[line[0]];a=0;total=math.log(float(r.first[b]));i=1
        while i<len(line):
            if line[i]==' ':
                c=ids[line[i+1]];total+=math.log(float(r.space[a,b]))+math.log(float(r.post[b,c]));a,b=1,c;i+=2
            else:
                c=ids[line[i]];total+=math.log(float(r.glyph[a,b,c]));a,b=b+2,c;i+=1
        return total+math.log(float(r.end[a,b]))-self.word_log(k)
