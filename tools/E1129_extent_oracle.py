"""Independent exact integrated Gamma-Poisson and count-allocation probabilities."""
from fractions import Fraction as F
from math import comb,factorial,prod,log,fsum
def lp(value):return log(value.numerator)-log(value.denominator)
def nb_exact(x,shape,rate):
    rate=F(rate);p=rate/(rate+1)
    assert x>=0 and shape>=1 and rate>0
    return F(comb(x+shape-1,x))*p**shape*(1-p)**x
def exact_probabilities(counts,mu):
    counts=tuple(counts);n=len(counts);s=sum(counts);b=2/F(mu);p=b/(b+1)
    independent=prod(x+1 for x in counts)*p**(2*n)*(1-p)**s
    shared=b*b*factorial(s+1)/((b+n)**(s+2)*prod(factorial(x) for x in counts))
    itotal=nb_exact(s,2*n,b);stotal=nb_exact(s,2,b/n)
    return dict(INDEPENDENT=dict(full=independent,total=itotal,allocation=independent/itotal),SHARED=dict(full=shared,total=stotal,allocation=shared/stotal))
def independent_score(counts,mu,full_line_logs,original_count_logs):
    n=len(counts);s=sum(counts);b=2/F(mu);prob=exact_probabilities(counts,mu);logs={m:{c:lp(v) for c,v in d.items()} for m,d in prob.items()};prefix=[];past=0
    for i,(x,old) in enumerate(zip(counts,original_count_logs)):
        fixed=lp(nb_exact(x,2,b));predicted=lp(nb_exact(x,2+past,b+i))
        assert abs(fixed-old)<=1e-9
        prefix.append(dict(position=i,x=x,shape_before=2+past,rate_before=str(b+i),predicted_before_update=True,
            independent_log_probability=fixed,shared_log_probability=predicted,original_independent_log_probability=old));past+=x
    assert abs(fsum(p['shared_log_probability'] for p in prefix)-logs['SHARED']['full'])<=1e-9
    gains={c:(logs['SHARED'][c]-logs['INDEPENDENT'][c])/log(2) for c in ('full','total','allocation')};oldfull=fsum(full_line_logs)
    group=dict(INDEPENDENT=oldfull,SHARED=oldfull+(logs['SHARED']['full']-logs['INDEPENDENT']['full']));losses={m:-v/log(2) for m,v in group.items()}
    return dict(mu=str(F(mu)),beta=str(b),n=n,total_excess=s,prequential=prefix,count_log_probabilities=logs,full_group_log_probabilities=group,losses_bits=losses,gains_bits=gains,
        conditional_character_log_probability=oldfull-logs['INDEPENDENT']['full'],original_independent_count_log_sum=fsum(original_count_logs),
        accounting_residual=gains['full']-gains['total']-gains['allocation'],full_group_gain_residual=gains['full']-(losses['INDEPENDENT']-losses['SHARED']),
        count_reference_residual=logs['INDEPENDENT']['full']-fsum(original_count_logs))
