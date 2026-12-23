"""Independent forward word absorption and backward remaining-glyph coefficients."""
import time
from fractions import Fraction as F
from math import log,exp,fsum
import numpy as np
from tools.E1124_line_oracle import LineOracle
from tools.E1112_word_oracle import S,END
def logsum(values):
    m=max(values);return m+log(fsum(exp(v-m) for v in values))
class CountOracle:
    def __init__(self,snapshot):
        oracle=LineOracle(snapshot);self.gs=oracle.glyphs;self.n=len(self.gs);g=self.n;a_values=(S,' ',*self.gs);self.first=np.array([float(oracle.first[u]) for u in self.gs])
        self.glyph=np.empty((g+2,g,g));self.space=np.empty((g+2,g));self.end=np.empty((g+2,g));self.post=np.empty((g,g))
        for i,a in enumerate(a_values):
            for j,b in enumerate(self.gs):
                row=oracle.row((a,b));self.glyph[i,j]=[float(row[u]) for u in self.gs];self.space[i,j]=float(row[' ']);self.end[i,j]=float(row[END])
        for j,b in enumerate(self.gs):self.post[j]=[float(oracle.row((b,' '))[u]) for u in self.gs]
    def absorb(self,deadline=None):
        g=self.n;mass=np.zeros((g+1,g+2,g));mass[0,0]=self.first
        for i in range(g):mass[i+1,1,i]=1.
        end=np.zeros(g+1);crossings=np.zeros((g+1,g))
        for step in range(100000):
            left=np.sum(mass,axis=(1,2))
            if float(left.max())<=1e-15:break
            if deadline is not None and time.monotonic()>deadline:raise TimeoutError('Registered audit phase cap')
            end+=np.sum(mass*self.end[None,:,:],axis=(1,2));cross=np.sum(mass*self.space[None,:,:],axis=1);crossings+=cross@self.post
            new=np.zeros_like(mass);new[:,2:]=np.einsum('sab,abu->sbu',mass,self.glyph);mass=new
            if float(np.max(np.abs(end+crossings.sum(axis=1)+mass.sum(axis=(1,2))-1)))>1e-11:raise ArithmeticError('Word absorption mass failed')
        else:raise ArithmeticError('Word absorption iteration cap; no extension')
        self.t0=float(end[0]);self.r0=crossings[0];self.t=end[1:];self.B=crossings[1:];self.event_mass=float((self.r0@self.B).sum())
        self.absorption=dict(steps=step,max_remaining_mass=float(mass.sum(axis=(1,2)).max()),max_mass_residual=float(np.max(np.abs(end+crossings.sum(axis=1)+mass.sum(axis=(1,2))-1))))
        return self
    def word_logs(self,max_k):
        values=[None,log(self.t0)];v=[log(x) for x in self.r0];b=np.log(self.B);t=np.log(self.t)
        for k in range(2,max_k+1):
            values.append(logsum([v[j]+t[j] for j in range(self.n)]));v=[logsum([v[i]+b[i,j] for i in range(self.n)]) for j in range(self.n)]
        return values
    def glyph_logs(self,max_l):
        g=self.n;remaining=np.zeros((3,g+2,g));remaining[2]=self.end;values=[None]
        for length in range(1,max_l+1):
            p=float(self.first@remaining[0,0]);values.append(log(p) if p>0 else None)
            new=np.empty_like(remaining)
            for c in range(3):
                direct=np.einsum('abu,bu->ab',self.glyph,remaining[c,2:]);spaced=self.space*(self.post@remaining[min(c+1,2),1])[None,:]
                new[c]=direct+spaced
            remaining=new
        return values
def fit_independently(amounts):
    n=len(amounts);total=sum(amounts);excess=total-3*n
    assert n>0 and all(isinstance(v,int) and v>=3 for v in amounts) and excess>0
    return dict(n=n,total_amount=total,total_excess=excess,mu=str(F(excess,n)),p=str(F(2*n,total-n)),mean_amount=str(F(total,n)),shape=2)
def prior_log(fit,amount):
    p=F(fit['p']);x=amount-3;assert x>=0
    value=(x+1)*p*p*(1-p)**x
    return log(value.numerator)-log(value.denominator)
def independent_score(raw_full,old_event,k,l,word_log,glyph_joint_log,word_fit,glyph_fit):
    prior=dict(WORD=prior_log(word_fit,k),GLYPH=prior_log(glyph_fit,l));selected=dict(WORD=word_log-old_event,GLYPH=glyph_joint_log-old_event)
    logs=dict(CONT=raw_full-old_event,WORD=raw_full+prior['WORD']-word_log,GLYPH=raw_full+prior['GLYPH']-glyph_joint_log);loss={m:-v/log(2) for m,v in logs.items()}
    gains=dict(G_over_W=loss['WORD']-loss['GLYPH'],G_over_CONT=loss['CONT']-loss['GLYPH'],W_over_CONT=loss['CONT']-loss['WORD'])
    residual=max(abs(gains[c]-(prior[m]-selected[m])/log(2)) for c,m in (('G_over_CONT','GLYPH'),('W_over_CONT','WORD')))
    return dict(eligible_log_probabilities=logs,losses_bits=loss,gains_bits=gains,budget_prior_logs=prior,old_selected_budget_logs=selected,
        accounting_residual=gains['G_over_W']-gains['G_over_CONT']+gains['W_over_CONT'],budget_ratio_residual=residual)
