"""E1128 charged glyph/word extent laws on the frozen continuous line process."""
from fractions import Fraction as F
from math import log,exp,fsum,isfinite
import numpy as np
from src.statistics.eligible_line import FrozenRows
from src.statistics.productive_q_words import START,EOS

class CountMarginals:
    def __init__(self,snapshot):
        law=FrozenRows(snapshot);self.glyphs=law.glyphs;g=len(self.glyphs);a_values=(START,' ',*self.glyphs);na=len(a_values);self.first=np.array([float(law.first[u]) for u in self.glyphs])
        self.glyph=np.empty((na,g,g));self.space=np.empty((na,g));self.end=np.empty((na,g));self.jump=np.empty((g,g));n=na*g
        q=np.zeros((n,n));r=np.empty((n,g))
        for ai,a in enumerate(a_values):
            for bi,b in enumerate(self.glyphs):
                row=law.row((a,b));self.glyph[ai,bi]=[float(row[u]) for u in self.glyphs];self.space[ai,bi]=float(row[' ']);self.end[ai,bi]=float(row[EOS])
                for ui,u in enumerate(self.glyphs):q[ai*g+bi,(bi+2)*g+ui]=float(row[u])
        for bi,b in enumerate(self.glyphs):self.jump[bi]=[float(law.row((b,' '))[u]) for u in self.glyphs]
        for ai in range(na):
            for bi in range(g):r[ai*g+bi]=self.space[ai,bi]*self.jump[bi]
        rhs=np.column_stack((self.end.reshape(-1),r));solved=np.linalg.solve(np.eye(n)-q,rhs)
        self.equation_residual=float(np.max(np.abs(solved-rhs-q@solved)));self.row_mass_residual=float(np.max(np.abs(solved.sum(axis=1)-1)))
        if max(self.equation_residual,self.row_mass_residual)>1e-11 or np.min(solved)<=0:raise ArithmeticError('Proper within-word absorption failed')
        self.t0=float(self.first@solved[:g,0]);self.r0=self.first@solved[:g,1:];self.t=solved[g:2*g,0];self.B=solved[g:2*g,1:]
        self.event_mass=float((self.r0@self.B).sum())
        if not 0<self.event_mass<1 or abs(self.t0+float(self.r0.sum())-1)>1e-11:raise ArithmeticError('Word-count selection normalization failed')
        self.states_count=n;self.max_glyph_mass_residual=0.
    def word_logs(self,max_k):
        if max_k<1:raise ValueError('Positive query range required')
        result=[None,log(self.t0)]
        if max_k>=2:
            mass=float(self.r0.sum());v=self.r0/mass;scale=log(mass)
            for k in range(2,max_k+1):
                result.append(scale+log(float(v@self.t)))
                raw=v@self.B;mass=float(raw.sum());v=raw/mass;scale+=log(mass)
        if fsum(exp(v) for v in result[1:])>1+1e-11:raise ArithmeticError('Queried word probabilities exceed total mass')
        return result
    def glyph_logs(self,max_l):
        if max_l<1:raise ValueError('Positive query range required')
        g=len(self.glyphs);alpha=np.zeros((3,g+2,g));alpha[0,0]=self.first;ended=0.;result=[None]
        for length in range(1,max_l+1):
            exits=np.sum(alpha*self.end[None,:,:],axis=(1,2));ended+=float(exits.sum());value=float(exits[2]);result.append(log(value) if value>0 else None)
            residual=abs(ended+float(alpha.sum())-float(exits.sum())-1);self.max_glyph_mass_residual=max(self.max_glyph_mass_residual,residual)
            if residual>1e-11:raise ArithmeticError('Glyph coefficient mass conservation failed')
            if length==max_l:break
            new=np.zeros_like(alpha)
            for c in range(3):
                new[c,2:]=np.einsum('ab,abu->bu',alpha[c],self.glyph)
                cross=np.sum(alpha[c]*self.space,axis=0);new[min(c+1,2),1]+=cross@self.jump
            alpha=new
        if fsum(exp(v) for v in result[1:] if v is not None)>self.event_mass+1e-11:raise ArithmeticError('Finite selected glyph prefix exceeds eligibility mass')
        return result
    def snapshot(self):return dict(glyph_alphabet=self.glyphs,states_count=self.states_count,t0=self.t0,r0=self.r0.tolist(),t=self.t.tolist(),B=self.B.tolist(),
        event_mass=self.event_mass,max_equation_residual=self.equation_residual,max_word_row_mass_residual=self.row_mass_residual,max_glyph_mass_residual=self.max_glyph_mass_residual)

def fit_budget(amounts):
    amounts=tuple(amounts)
    if not amounts or any(not isinstance(v,int) or v<3 for v in amounts):raise ValueError('Original nonempty >=3 amounts required')
    excess=sum(v-3 for v in amounts);mu=F(excess,len(amounts))
    if mu<=0:raise ValueError('Positive excess mean required; no smoothing/support repair')
    p=2/(2+mu)
    return dict(n=len(amounts),total_amount=sum(amounts),total_excess=excess,mu=str(mu),p=str(p),mean_amount=str(3+mu),shape=2)
def budget_log(fit,amount):
    if amount<3 or not isinstance(amount,int):raise ValueError('Eligible realized amount required')
    p=F(fit['p']);x=amount-3
    return log(x+1)+2*log(float(p))+x*log(float(1-p))
def assess(raw_full_log,old_event_log,k,l,word_log,glyph_joint_log,word_fit,glyph_fit):
    if min(k,l)<3 or k>l or not all(isfinite(v) for v in (raw_full_log,old_event_log,word_log,glyph_joint_log)):raise ValueError('Original supported eligible line required')
    base=raw_full_log-old_event_log;marginal=dict(WORD=word_log-old_event_log,GLYPH=glyph_joint_log-old_event_log)
    prior=dict(WORD=budget_log(word_fit,k),GLYPH=budget_log(glyph_fit,l));shift={m:prior[m]-marginal[m] for m in ('WORD','GLYPH')}
    logs=dict(CONT=base,WORD=base+shift['WORD'],GLYPH=base+shift['GLYPH'])
    if any(v>1e-9 for v in logs.values()):raise ArithmeticError('Charged eligible probability above one')
    loss={m:-v/log(2) for m,v in logs.items()};gains=dict(G_over_W=loss['WORD']-loss['GLYPH'],G_over_CONT=loss['CONT']-loss['GLYPH'],W_over_CONT=loss['CONT']-loss['WORD'])
    residual=gains['G_over_W']-gains['G_over_CONT']+gains['W_over_CONT'];ratio=max(abs(gains[m+'_over_CONT']-shift[b]/log(2)) for m,b in (('G','GLYPH'),('W','WORD')))
    if max(abs(residual),ratio)>1e-9:raise ArithmeticError('Full-line/budget gain accounting failed')
    return dict(eligible_log_probabilities=logs,losses_bits=loss,gains_bits=gains,budget_prior_logs=prior,old_selected_budget_logs=marginal,
        accounting_residual=residual,budget_ratio_residual=ratio)
