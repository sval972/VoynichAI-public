"""E1127 complete-line densities from frozen word factors, with count cancellation."""
from fractions import Fraction as F
from math import log,fsum,isfinite

MODELS=('LMRESET','CONT','MIXRESET');CONTRASTS=('MIX_over_LM','MIX_over_CONT','CONT_over_LM')
def selected_logs(weights,cuts):
    n=len(weights);cuts=tuple(cuts)
    if not n or cuts!=tuple(sorted(set(cuts))) or any(not 0<i<n for i in cuts) or any(len(row)!=n-j for j,row in enumerate(weights)):
        raise ValueError('Original complete segment matrix and ordered cuts required')
    bounds=(0,*cuts,n);values=[weights[a][b-a-1] for a,b in zip(bounds,bounds[1:])]
    if any(not isfinite(v) or v>1e-10 for v in values):raise ValueError('Supported proper complete-word log densities required')
    return values
def assess(mix,lm,rho,old_full_logs,normalizer_logs):
    if len(mix)!=len(lm) or len(mix)<3:raise ValueError('Same original eligible >=3word line required')
    rho=F(rho)
    if not 0<rho<1:raise ValueError('Proper frozen geometric law required')
    if any(not isfinite(v) or v>1e-10 for v in (*mix,*lm)):raise ValueError('Proper positive complete-word support required')
    count=log(float(rho))+(len(mix)-1)*log(float(1-rho));expected_norm=2*log(float(1-rho))
    if abs(normalizer_logs['LMRESET']-expected_norm)>1e-9 or abs(normalizer_logs['MIXRESET']-expected_norm)>1e-9:raise ValueError('Identical frozen word-count selection masses required')
    if abs(count+fsum(lm)-old_full_logs['LMRESET'])>1e-9:raise ArithmeticError('Original LM full-line numerator mismatch')
    raw={**old_full_logs,'MIXRESET':count+fsum(mix)};eligible={m:raw[m]-normalizer_logs[m] for m in MODELS}
    if any(v>1e-9 for v in eligible.values()):raise ArithmeticError('Eligible full-line probability above one')
    loss={m:-eligible[m]/log(2) for m in MODELS};full_loss={m:-raw[m]/log(2) for m in MODELS}
    gains=dict(MIX_over_LM=loss['LMRESET']-loss['MIXRESET'],MIX_over_CONT=loss['CONT']-loss['MIXRESET'],CONT_over_LM=loss['LMRESET']-loss['CONT'])
    contribution=[(a-b)/log(2) for a,b in zip(mix,lm)];cancel=gains['MIX_over_LM']-fsum(contribution)
    accounting=gains['MIX_over_LM']-gains['MIX_over_CONT']-gains['CONT_over_LM']
    if max(abs(cancel),abs(accounting),abs(gains['MIX_over_LM']-(full_loss['LMRESET']-full_loss['MIXRESET'])))>1e-9:raise ArithmeticError('Spelling/count/contrast conservation failed')
    return dict(full_log_probabilities=raw,eligible_log_probabilities=eligible,losses_bits=loss,unconditioned_losses_bits=full_loss,gains_bits=gains,
        geometric_count_logfactor=count,word_spelling_gains_bits=contribution,stopping_cancellation_residual=cancel,accounting_residual=accounting)
