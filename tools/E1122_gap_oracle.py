"""Independent unrestricted segment partition and postfreeze same-k control."""
from math import log,exp,fsum,isfinite
from fractions import Fraction as F
from tools.E1121_lm_oracle import LMOracle
def total(values):
    values=list(values);m=max(values,default=-float('inf'))
    return m+log(fsum(exp(v-m) for v in values)) if isfinite(m) else m
class SegmentOracle:
    def __init__(self,old_model):
        self.lm=LMOracle(old_model['word']);self.nlines=len(old_model['fit_source_indices']);self.nwords=sum(n for r in old_model['word']['prior']['words'] for _,n in r['entries'])
        self.rho=F(2*self.nlines+1,2*self.nwords+2)
    def snapshot(self):return dict(fit_lines=self.nlines,fit_words=self.nwords,rho=str(self.rho),lm=self.lm.snapshot(),held_count_input=False)
    def predict(self,stream):
        weights=self.lm.weights(stream);n=len(stream)
        for j,row in enumerate(weights):
            factor=log(float(self.rho if j==0 else 1-self.rho))
            weights[j]=[v+factor for v in row]
        prefix=[0.]+[-float('inf')]*n
        for i in range(1,n+1):prefix[i]=total(prefix[j]+weights[j][i-j-1] for j in range(i))
        suffix=[-float('inf')]*n+[0.]
        for j in reversed(range(n)):suffix[j]=total(weights[j][i-j-1]+suffix[i] for i in range(j+1,n+1))
        z=prefix[n];assert abs(z-suffix[0])<=1e-9
        marginals=[exp(prefix[i]+suffix[i]-z) for i in range(1,n)]
        return dict(segment_logs=weights,log_partition=z,marginals=marginals,expected_words=1+fsum(marginals))
def score_segments(pred,cuts):
    n=len(pred['marginals'])+1;bounds=(0,*cuts,n);numerator=fsum(pred['segment_logs'][a][b-a-1] for a,b in zip(bounds,bounds[1:]));lp=numerator-pred['log_partition'];expected=pred['expected_words'];actual=len(cuts)+1
    return dict(log_numerator=numerator,log_probability=lp,bits=-lp/log(2),brier_sum=fsum((p-int(i in cuts))**2 for i,p in enumerate(pred['marginals'],1)),
        expected_words=expected,actual_words=actual,count_squared_error=(expected-actual)**2,count_bias=expected-actual)
def conditioned_control(prediction,cuts):
    # Audit/qualification only. Never called by count-free producer prediction.
    n=len(prediction['marginals'])+1;ncuts=len(cuts);neg=-float('inf');forward=[[[neg,neg] for _ in range(n)] for _ in range(ncuts+1)]
    forward[0][0][1]=prediction['initial_log_factor'];potentials=prediction['potentials'];terminal=prediction['terminal_logs']
    for i in range(1,n):
        for c in range(min(i,ncuts)+1):
            for b in (0,1):
                if c>=b:forward[c][i][b]=total(forward[c-b][i-1][a]+potentials[i-1][a][b] for a in (0,1))
    backward=[[[neg,neg] for _ in range(n)] for _ in range(ncuts+1)];backward[0][-1]=terminal[:]
    for i in reversed(range(n-1)):
        for c in range(ncuts+1):
            for a in (0,1):backward[c][i][a]=total(potentials[i][a][b]+backward[c-b][i+1][b] for b in (0,1) if c>=b)
    z=total(forward[ncuts][-1][b]+terminal[b] for b in (0,1));marginals=[]
    for i in range(1,n):marginals.append(fsum(exp(forward[c][i][1]+backward[ncuts-c][i][1]-z) for c in range(ncuts+1) if isfinite(forward[c][i][1]+backward[ncuts-c][i][1])))
    previous=1;terms=[prediction['initial_log_factor']]
    for i,matrix in enumerate(potentials,1):b=int(i in cuts);terms.append(matrix[previous][b]);previous=b
    terms.append(terminal[previous]);numerator=fsum(terms)
    return dict(log_partition=z,log_probability=numerator-z,marginals=marginals)
