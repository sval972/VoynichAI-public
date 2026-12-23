"""E1129 Gamma-Poisson group sharing; fixed one-line NB2marginals."""
from fractions import Fraction as F
from math import log,lgamma,fsum,isfinite

MODELS=('INDEPENDENT','SHARED');COMPONENTS=('full','total','allocation')
def checked_counts(counts):
    counts=tuple(counts)
    if not counts or any(not isinstance(x,int) or x<0 for x in counts):raise ValueError('Nonempty original nonnegative excesscounts required')
    return counts
def nb_log(x,shape,rate):
    rate=F(rate)
    if not isinstance(x,int) or x<0 or not isinstance(shape,int) or shape<1 or rate<=0:raise ValueError('Proper integer-shape predictive count law required')
    return lgamma(shape+x)-lgamma(shape)-lgamma(x+1)+shape*log(float(rate/(rate+1)))+x*log(float(1/(rate+1)))
def evaluate(counts,mu,full_line_logs,original_count_logs):
    counts=checked_counts(counts);mu=F(mu)
    if mu<=0 or len(counts)!=len(full_line_logs) or len(counts)!=len(original_count_logs):raise ValueError('Same supported original line opportunities and frozen positive mean required')
    if any(not isfinite(v) or v>1e-9 for v in (*full_line_logs,*original_count_logs)):raise ValueError('Supported original complete-line/count densities required')
    beta=2/mu;prefix=[];past_sum=0;past_n=0
    for x,old in zip(counts,original_count_logs):
        fixed=nb_log(x,2,beta);predicted=nb_log(x,2+past_sum,beta+past_n)
        if abs(fixed-old)>1e-9:raise ArithmeticError('Original NB2marginal changed')
        prefix.append(dict(position=past_n,x=x,shape_before=2+past_sum,rate_before=str(beta+past_n),predicted_before_update=True,
            independent_log_probability=fixed,shared_log_probability=predicted,original_independent_log_probability=old))
        past_sum+=x;past_n+=1
    n=len(counts);s=sum(counts);ind=fsum(r['independent_log_probability'] for r in prefix);shared=fsum(r['shared_log_probability'] for r in prefix)
    itotal=nb_log(s,2*n,beta);stotal=nb_log(s,2,beta/n)
    countlogs=dict(INDEPENDENT=dict(full=ind,total=itotal,allocation=ind-itotal),SHARED=dict(full=shared,total=stotal,allocation=shared-stotal))
    if any(v>1e-9 for d in countlogs.values() for v in d.values()):raise ArithmeticError('Count probability above one')
    gains={c:(countlogs['SHARED'][c]-countlogs['INDEPENDENT'][c])/log(2) for c in COMPONENTS};oldfull=fsum(full_line_logs)
    conditional=oldfull-ind;group=dict(INDEPENDENT=oldfull,SHARED=oldfull+(shared-ind));losses={m:-v/log(2) for m,v in group.items()}
    if conditional>1e-9 or group['SHARED']>1e-9:raise ArithmeticError('Complete conditional character/group probability above one')
    residual=gains['full']-gains['total']-gains['allocation'];fullcheck=gains['full']-(losses['INDEPENDENT']-losses['SHARED']);countref=ind-fsum(original_count_logs)
    if max(abs(residual),abs(fullcheck),abs(countref))>1e-9:raise ArithmeticError('Full/count/component/marginal accounting failed')
    return dict(mu=str(mu),beta=str(beta),n=n,total_excess=s,prequential=prefix,count_log_probabilities=countlogs,full_group_log_probabilities=group,
        losses_bits=losses,gains_bits=gains,conditional_character_log_probability=conditional,original_independent_count_log_sum=fsum(original_count_logs),
        accounting_residual=residual,full_group_gain_residual=fullcheck,count_reference_residual=countref)
