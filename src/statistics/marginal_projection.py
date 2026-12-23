"""E1123 parameter-free independent projection of a frozen binary cut law."""
from math import log1p,exp,fsum,isfinite,log
NEG=-float('inf');LN2=log(2)
def plus(a,b):
    if a==NEG:return b
    if b==NEG:return a
    hi=max(a,b);return hi+log1p(exp(min(a,b)-hi))
def all_count_logs(rows):
    coefficients=[0.]
    for zero,one in rows:
        old=coefficients;coefficients=[]
        for k in range(len(old)+1):coefficients.append(plus(old[k]+zero if k<len(old) else NEG,old[k-1]+one if k else NEG))
    return coefficients
def project(prediction):
    initial=prediction['initial_log_factor'];matrices=prediction['potentials'];terminal=prediction['terminal_logs'];n=len(matrices)+1
    if len(terminal)!=2 or len(prediction['marginals'])!=n-1 or not isfinite(initial):raise ValueError('Frozen binary graph shape required')
    if any(len(m)!=2 or any(len(r)!=2 or any(not isfinite(x) for x in r) for r in m) for m in matrices) or any(not isfinite(x) for x in terminal):raise ValueError('Positive finite graph factors required')
    forward=[[NEG,initial]]
    for m in matrices:forward.append([plus(forward[-1][0]+m[0][b],forward[-1][1]+m[1][b]) for b in (0,1)])
    z=plus(forward[-1][0]+terminal[0],forward[-1][1]+terminal[1]);backward=[None]*n;backward[-1]=terminal[:]
    for i in range(n-2,-1,-1):backward[i]=[plus(matrices[i][a][0]+backward[i+1][0],matrices[i][a][1]+backward[i+1][1]) for a in (0,1)]
    if abs(z-prediction['log_partition'])>1e-9:raise ArithmeticError('Original partition not recovered')
    rows=[]
    for i in range(1,n):
        raw=[forward[i][b]+backward[i][b] for b in (0,1)];normal=plus(*raw);rows.append([v-normal for v in raw])
    marginals=[exp(r[1]) for r in rows];difference=max([abs(a-b) for a,b in zip(marginals,prediction['marginals'])]+[0.])
    expected=1+fsum(marginals)
    if difference>1e-10 or abs(expected-prediction['expected_words'])>1e-9:raise ArithmeticError('Projection does not preserve original marginal/count')
    countlogs=all_count_logs(rows);logmass=NEG
    for v in countlogs:logmass=plus(logmass,v)
    countmean=fsum((i+1)*exp(v) for i,v in enumerate(countlogs))
    if abs(logmass)>1e-10 or abs(countmean-expected)>1e-9:raise ArithmeticError('Count distribution fails normalization/mean identity')
    return dict(binary_log_probabilities=rows,count_log_probabilities=countlogs,marginals=marginals,expected_words=expected,
        recovered_state_log_partition=z,max_original_marginal_difference=difference,count_log_mass=logmass,
        count_mean_difference=countmean-expected,held_count_input=False,new_fit=False)
def score(projection,cuts,state_total_logp,state_placement_logp,original_brier):
    cuts=tuple(cuts);ngaps=len(projection['marginals'])
    if cuts!=tuple(sorted(set(cuts))) or any(not 0<i<=ngaps for i in cuts):raise ValueError('Original valid mask required')
    selected=set(cuts);product_total=fsum(row[int(i in selected)] for i,row in enumerate(projection['binary_log_probabilities'],1))
    product_count=projection['count_log_probabilities'][len(cuts)];product_placement=product_total-product_count
    state_count=state_total_logp-state_placement_logp
    logs={'COUPLED':dict(total=state_total_logp,placement=state_placement_logp,count=state_count),
          'PRODUCT':dict(total=product_total,placement=product_placement,count=product_count)}
    if any(not isfinite(v) or v>1e-8 for d in logs.values() for v in d.values()):raise ArithmeticError('Invalid mask/count/placement density')
    losses={m:{k:-v/LN2 for k,v in d.items()} for m,d in logs.items()};gains={k:(logs['COUPLED'][k]-logs['PRODUCT'][k])/LN2 for k in ('total','placement','count')}
    residual=gains['total']-gains['placement']-gains['count'];brier=fsum((p-int(i in selected))**2 for i,p in enumerate(projection['marginals'],1))
    if abs(residual)>1e-9 or abs(brier-original_brier)>1e-9:raise ArithmeticError('Conserved score or marginal Brier identity failed')
    return dict(log_probabilities=logs,losses_bits=losses,gains_bits=gains,accounting_residual=residual,
        marginal_brier_difference=brier-original_brier,actual_words=len(cuts)+1)
