"""Independent normalized smoother and balanced count-polynomial oracle."""
from math import log,exp,fsum,isfinite
NEG=-float('inf')
def total(values):
    values=list(values);high=max(values,default=NEG)
    return high+log(fsum(exp(v-high) for v in values)) if isfinite(high) else high
def convolution(a,b):return [total(a[j]+b[i-j] for j in range(max(0,i-len(b)+1),min(i,len(a)-1)+1)) for i in range(len(a)+len(b)-1)]
def count_polynomial(rows):
    if not rows:return [0.]
    if len(rows)==1:return rows[0][:]
    split=len(rows)//2;return convolution(count_polynomial(rows[:split]),count_polynomial(rows[split:]))
def independent_projection(prediction):
    matrices=prediction['potentials'];terminal=prediction['terminal_logs'];alpha=[[NEG,0.]];scales=[]
    for matrix in matrices:
        row=[total(alpha[-1][a]+matrix[a][b] for a in (0,1)) for b in (0,1)];scale=total(row);scales.append(scale);alpha.append([v-scale for v in row])
    end=total(alpha[-1][b]+terminal[b] for b in (0,1));beta=[[0.,0.] for _ in alpha];beta[-1]=[v-end for v in terminal]
    for i in reversed(range(len(matrices))):beta[i]=[total(matrices[i][a][b]+beta[i+1][b] for b in (0,1))-scales[i] for a in (0,1)]
    rows=[]
    for i in range(1,len(alpha)):
        raw=[alpha[i][b]+beta[i][b] for b in (0,1)];denominator=total(raw);rows.append([v-denominator for v in raw])
    coefficients=count_polynomial(rows);prob=[exp(row[1]) for row in rows]
    return dict(binary_logs=rows,count_logs=coefficients,marginals=prob,expected_words=1+fsum(prob),
        log_partition=prediction['initial_log_factor']+fsum(scales)+end)
def independent_score(projection,cuts,state_total,state_placement,old_brier):
    product=fsum(projection['binary_logs'][i-1][int(i in cuts)] for i in range(1,len(projection['binary_logs'])+1));count=projection['count_logs'][len(cuts)]
    statecount=state_total-state_placement
    logs={'COUPLED':dict(total=state_total,placement=state_placement,count=statecount),'PRODUCT':dict(total=product,placement=product-count,count=count)}
    losses={m:{k:-v/log(2) for k,v in d.items()} for m,d in logs.items()};gains={k:losses['PRODUCT'][k]-losses['COUPLED'][k] for k in ('total','placement','count')}
    brier=fsum((p-int(i in cuts))**2 for i,p in enumerate(projection['marginals'],1))
    return dict(log_probabilities=logs,losses_bits=losses,gains_bits=gains,accounting_residual=gains['total']-gains['placement']-gains['count'],
        marginal_brier_difference=brier-old_brier,actual_words=len(cuts)+1)
