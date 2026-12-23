"""E1122 local cut-state representation; prediction has no held count argument."""
from math import log,exp,fsum,isfinite
from fractions import Fraction as F
from src.statistics.empirical_mask_ablation import LMOnlyMask
from src.statistics.productive_q_words import START
def logsum(values):
    values=list(values);m=max(values,default=-float('inf'))
    return m+log(fsum(exp(x-m) for x in values)) if isfinite(m) else m
def checked_cuts(cuts,n):
    cuts=tuple(cuts)
    if cuts!=tuple(sorted(set(cuts))) or any(not 0<i<n for i in cuts):raise ValueError('Unique ordered internal cuts required')
    return cuts
def target_metrics(logp,marginals,cuts):
    cuts=checked_cuts(cuts,len(marginals)+1)
    if logp>1e-8:raise ArithmeticError('Complete mask density above one')
    expected=1+fsum(marginals);actual=len(cuts)+1;selected=set(cuts)
    return dict(log_probability=logp,bits=-logp/log(2),brier_sum=fsum((p-int(i in selected))**2 for i,p in enumerate(marginals,1)),
        expected_words=expected,actual_words=actual,count_squared_error=(expected-actual)**2,count_bias=expected-actual)
class CountFreeGraph:
    def __init__(self,old_model):
        self.law=LMOnlyMask(old_model['word']);self.fit_lines=len(old_model['fit_source_indices']);self.fit_words=self.law.prior.totals['ALL']
        if self.fit_lines<=0 or self.fit_words<self.fit_lines or len(set(old_model['fit_source_indices']))!=self.fit_lines:
            raise ValueError('Positive distinct fitting-line/word count identities required')
        self.rho=F(2*self.fit_lines+1,2*self.fit_words+2)
        if not 0<self.rho<1:raise ValueError('Proper geometric count law required')
    def snapshot(self):return dict(fit_lines=self.fit_lines,fit_words=self.fit_words,rho=str(self.rho),lm=self.law.snapshot(),held_count_input=False)
    def predict(self,stream):
        stream=tuple(stream);n=len(stream)
        if not n or not set(stream)<=set(self.law.alphabet):raise ValueError('Supported nonempty glyph stream required')
        initial=log(float(self.rho))+self.law.first[stream[0]]+self.law.factors[None,stream[0]=='q'];potentials=[]
        for i in range(1,n):
            matrix=[]
            for previous_cut in (0,1):
                context=(START,stream[i-1]) if previous_cut or i==1 else stream[i-2:i]
                row=self.law.row(context)
                matrix.append([row[stream[i]],row['<EOS>']+log(float(1-self.rho))+self.law.first[stream[i]]+self.law.factors[stream[i-1]=='y',stream[i]=='q']])
            potentials.append(matrix)
        terminal=[self.law.row((START,stream[-1]) if cut or n==1 else stream[-2:])['<EOS>'] for cut in (0,1)]
        alpha=[[-float('inf'),initial]]
        for matrix in potentials:alpha.append([logsum(alpha[-1][a]+matrix[a][b] for a in (0,1)) for b in (0,1)])
        z=logsum(alpha[-1][b]+terminal[b] for b in (0,1));beta=[None]*n;beta[-1]=terminal[:]
        for i in range(n-2,-1,-1):beta[i]=[logsum(potentials[i][a][b]+beta[i+1][b] for b in (0,1)) for a in (0,1)]
        if abs(z-(initial+beta[0][1]))>1e-9:raise ArithmeticError('Forward/backward free partition disagreement')
        marginals=[exp(alpha[i][1]+beta[i][1]-z) for i in range(1,n)]
        if any(p<0 or p>1+1e-8 for p in marginals):raise ArithmeticError('Invalid free cut marginal')
        expected=1+fsum(marginals)
        if not 1-1e-8<=expected<=n+1e-8:raise ArithmeticError('Invalid expected word count')
        return dict(initial_log_factor=initial,potentials=potentials,terminal_logs=terminal,log_partition=z,marginals=marginals,expected_words=expected,
            fixed_initial_state=1,all_masks=True,held_count_input=False)
def score_state(prediction,cuts):
    cuts=checked_cuts(cuts,len(prediction['marginals'])+1);selected=set(cuts);previous=1;terms=[prediction['initial_log_factor']]
    for i,matrix in enumerate(prediction['potentials'],1):
        current=int(i in selected);terms.append(matrix[previous][current]);previous=current
    terms.append(prediction['terminal_logs'][previous]);numerator=fsum(terms)
    return dict(log_numerator=numerator,**target_metrics(numerator-prediction['log_partition'],prediction['marginals'],cuts))
def predict_gaps(probabilities):
    ps=list(probabilities)
    if any(not 0<p<1 for p in ps):raise ValueError('Proper frozen gap probabilities required')
    return dict(marginals=ps,expected_words=1+fsum(ps),log_partition=0.,all_masks=True,held_count_input=False)
def score_gaps(prediction,cuts):
    cuts=checked_cuts(cuts,len(prediction['marginals'])+1);selected=set(cuts)
    numerator=fsum(log(p if i in selected else 1-p) for i,p in enumerate(prediction['marginals'],1))
    return dict(log_numerator=numerator,**target_metrics(numerator,prediction['marginals'],cuts))
