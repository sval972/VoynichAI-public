"""Independent first-separator count split, exact backoff and Neumann wordmass."""
import math,time
from collections import Counter,defaultdict
from fractions import Fraction as F
import numpy as np
from tools.E1124_line_oracle import LineOracle
from tools.E1112_word_oracle import S,END

class OnsetOracle:
    def __init__(self,snapshot,fit_lines):
        self.original=LineOracle(snapshot);self.glyphs=self.original.glyphs;self.first=self.original.first;self.options=self.original.prior.options;self.zero=self.original.prior.zero['LINE'];self.one={k[1]:v for k,v in self.original.prior.one.items() if k[0]=='LINE'};self.split={r:defaultdict(Counter) for r in ('FIRST','BODY')};all0=Counter();all1=defaultdict(Counter);all2=defaultdict(Counter);self.fit_events=0;self.cache={}
        for sequence in fit_lines:
            line=''.join(sequence);first_space=line.find(' ');first_space=len(line) if first_space<0 else first_space;h=(S,S)
            for i,u in enumerate([*line,END]):
                role='FIRST' if i<=first_space else 'BODY';self.split[role][h][u]+=1;all0[u]+=1;all1[h[-1]][u]+=1;all2[h][u]+=1;self.fit_events+=1;h=(h[-1],u)
        assert all0==self.zero and dict(all1)==self.one and dict(all2)=={k[1]:v for k,v in self.original.prior.two.items() if k[0]=='LINE'} and self.fit_events==snapshot['total']
    def row(self,role,h):
        h=tuple(h);key=role,h
        if key not in self.cache:
            a=self.zero;b=self.one.get(h[-1],{});c=self.split[role].get(h,{});n0=sum(a.values());n1=sum(b.values());n2=sum(c.values());p={}
            for u in self.options:
                low=(F(a.get(u,0))+F(1,10))/(F(n0)+F(len(self.options),10));middle=F(b.get(u,0),n1+20)+F(20,n1+20)*low;p[u]=F(c.get(u,0),n2+20)+F(20,n2+20)*middle
            allowed=self.glyphs if h[-1]==' ' else self.options;den=sum(p[u] for u in allowed);self.cache[key]={u:p[u]/den for u in allowed};assert sum(self.cache[key].values())==1 and min(self.cache[key].values())>0
        return self.cache[key]
    def global_row(self,h):return self.original.row(h)
    def snapshot(self):return dict(fit_events=self.fit_events,roles={r:[dict(context=list(h),counts=dict(sorted(c.items()))) for h,c in sorted(self.split[r].items())] for r in ('FIRST','BODY')},global_initial_unchanged=True,global_c0_c1_backoff_unchanged=True,strength=20)

class OnsetNeumann:
    def __init__(self,law,deadline=None):
        self.law=law;self.gs=tuple(law.glyphs);g=len(self.gs);self.first=np.array([float(law.first[u]) for u in self.gs]);self.post=np.array([[float(law.row('BODY',(b,' '))[u]) for u in self.gs] for b in self.gs]);self.arrays={};self.hs=[None];self.scales=[None];self.logs={};self.deadline=deadline;self.max_tail=0.;self.max_iterations=0
        for role in ('FIRST','BODY'):
            glyph=np.empty((g+2,g,g));space=np.empty((g+2,g));end=np.empty_like(space)
            for i,a in enumerate((S,' ',*self.gs)):
                for j,b in enumerate(self.gs):
                    row=law.row(role,(a,b));glyph[i,j]=[float(row[u]) for u in self.gs];space[i,j]=float(row[' ']);end[i,j]=float(row[END])
            self.arrays[role]=glyph,space,end
    def solve(self,role,rhs):
        glyph,space,end=self.arrays[role];contract=float(np.max(glyph.sum(axis=2)));assert 0<contract<1;value=np.zeros_like(rhs)
        for step in range(10000):
            new=rhs+np.einsum('abu,bu->ab',glyph,value[2:]);tail=float(np.max(np.abs(new-value)))/(1-contract);value=new
            if self.deadline is not None and step%25==0:assert time.monotonic()<self.deadline
            if tail<=1e-14*float(rhs.max()):break
        else:raise ArithmeticError('Frozen Neumann10000 cap')
        self.max_tail=max(self.max_tail,tail);self.max_iterations=max(self.max_iterations,step+1);assert np.all(value>0);return value
    def ensure_body(self,k):
        while len(self.hs)<=k:
            m=len(self.hs);g,s,e=self.arrays['BODY'];rhs=e if m==1 else s*(self.post@self.hs[-1][1])[None,:];value=self.solve('BODY',rhs);scale=float(value.max());self.hs.append(value/scale);self.scales.append(math.log(scale)+(0 if m==1 else self.scales[-1]))
    def word_log(self,k):
        if type(k)!=int or not 1<=k<=64:raise ValueError('Frozen64word bound')
        if k not in self.logs:
            g,s,e=self.arrays['FIRST']
            if k==1:rhs=e;carry=0.
            else:self.ensure_body(k-1);rhs=s*(self.post@self.hs[k-1][1])[None,:];carry=self.scales[k-1]
            value=self.solve('FIRST',rhs);self.logs[k]=math.log(float(self.first@value[0]))+carry
        return self.logs[k]
