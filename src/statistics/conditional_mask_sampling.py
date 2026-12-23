"""Exact-count binary mask sampling from frozen log potentials; no target cuts."""
import math
NEG=-float('inf')
def plus(a,b):
    if a==NEG:return b
    if b==NEG:return a
    hi=max(a,b);return hi+math.log1p(math.exp(min(a,b)-hi))
class MaskCensor(Exception):
    def __init__(self,stage,prefix=None):self.stage=stage;self.prefix=list(prefix or []);super().__init__(stage)
    def record(self):return dict(stage=self.stage,cut_prefix=self.prefix,original_partial=True)
class BinaryCountBridge:
    def __init__(self,potentials,terminal_logs,required_cuts):
        n=len(potentials);q=required_cuts
        if type(q)!=int or not 0<=q<=n:raise ValueError('Supported given integer cut count')
        if n+1+q>4096:raise MaskCensor('line_event_cap')
        if len(terminal_logs)!=2 or any(not math.isfinite(x) for x in terminal_logs) or any(len(m)!=2 or any(len(row)!=2 or any(not math.isfinite(x) for x in row) for row in m) for m in potentials):raise ValueError('Positive finite frozen two-state log factors required')
        self.m=potentials;self.t=terminal_logs;self.q=q;self.n=n;b=[[[NEG]*(q+1) for _ in range(2)] for _ in range(n+1)]
        for a in (0,1):b[n][a][0]=terminal_logs[a]
        for i in range(n-1,-1,-1):
            for a in (0,1):
                for c in range(min(q,n-i)+1):
                    z0=potentials[i][a][0]+b[i+1][0][c];z1=potentials[i][a][1]+b[i+1][1][c-1] if c else NEG;b[i][a][c]=plus(z0,z1)
        self.b=b;self.log_partition=b[0][1][q]
        if not math.isfinite(self.log_partition):raise ArithmeticError('Given count has zero conditional mass')
    def mask_log_probability(self,cuts):
        if len(cuts)!=self.q or list(cuts)!=sorted(set(cuts)) or any(type(c)!=int or not 1<=c<=self.n for c in cuts):raise ValueError('Complete generated mask with exact given cut count required')
        selected=set(cuts);a=1;terms=[]
        for i,m in enumerate(self.m,1):c=int(i in selected);terms.append(m[a][c]);a=c
        return math.fsum(terms+[self.t[a]])-self.log_partition
    def sample(self,rng):
        a=1;remaining=self.q;cuts=[];trace=[];maximum=0.
        for i,m in enumerate(self.m):
            z0=m[a][0]+self.b[i+1][0][remaining];z1=m[a][1]+self.b[i+1][1][remaining-1] if remaining else NEG;den=self.b[i][a][remaining]
            p0=math.exp(z0-den) if z0!=NEG else 0.;p1=math.exp(z1-den) if z1!=NEG else 0.;maximum=max(maximum,abs(p0+p1-1))
            if maximum>1e-10 or not 0<=p0<=1:raise MaskCensor('conditional_mass',cuts)
            c=int(rng.random()>=p0);selected=z1 if c else z0
            if not math.isfinite(selected):raise MaskCensor('unsupported_sample',cuts)
            trace.append(selected-den)
            if c:cuts.append(i+1);remaining-=1
            a=c
        if remaining!=0:raise MaskCensor('count_conservation',cuts)
        logp=self.mask_log_probability(cuts);residual=abs(math.fsum(trace)-logp)
        if residual>1e-9 or logp>1e-9:raise MaskCensor('density_trace',cuts)
        return dict(cuts=cuts,conditional_log_probability=logp,trace_residual=residual,max_transition_mass_residual=maximum)
def gap_potentials(probabilities):
    if any(not 0<p<1 for p in probabilities):raise ValueError('Original proper GAP4 probabilities required')
    return [[[math.log1p(-p),math.log(p)],[math.log1p(-p),math.log(p)]] for p in probabilities],[0.,0.]
