"""Same finite mask law, one all-position vector sum per segment count."""
import numpy as np
from math import fsum,isfinite,log
def logsum_axis(values,axis):
    maximum=values.max(axis=axis,keepdims=True);shift=np.where(np.isfinite(maximum),maximum,0.)
    with np.errstate(divide='ignore'):
        total=np.log(np.exp(values-shift).sum(axis=axis,keepdims=True))+shift
    return np.squeeze(total,axis=axis)
def partition(weights,k):
    n=len(weights)
    if not n or not 1<=k<=n or any(len(row)!=n-j or any(not isfinite(v) for v in row) for j,row in enumerate(weights)):
        raise ValueError('Complete finite nonempty segment weights and feasible k required')
    matrix=np.full((n+1,n+1),-np.inf)
    for j,row in enumerate(weights):matrix[j,j+1:]=row
    forward=np.full((k+1,n+1),-np.inf);backward=np.full_like(forward,-np.inf);forward[0,0]=0.;backward[0,n]=0.
    for t in range(1,k+1):
        forward[t]=logsum_axis(forward[t-1,:,None]+matrix,axis=0)
        backward[t]=logsum_axis(matrix+backward[t-1,None,:],axis=1)
    z=float(forward[k,n])
    if not isfinite(z) or abs(z-float(backward[k,0]))>1e-8:raise ArithmeticError('Partition recursion disagreement')
    if k>1:marginals=np.exp(forward[1:k,1:n]+backward[k-1:0:-1,1:n]-z).sum(axis=0).tolist()
    else:marginals=[0.]*(n-1)
    if any(p<0 or p>1+1e-8 for p in marginals):raise ArithmeticError('Invalid conditional marginal')
    residual=abs(fsum(marginals)-(k-1))
    if residual>1e-8:raise ArithmeticError('Conditional cut-count residual exceeds bound')
    return dict(log_partition=z,marginals=marginals,expected_cut_residual=residual)
def evaluate_mask(weights,cuts):
    n=len(weights);cuts=tuple(cuts)
    if cuts!=tuple(sorted(set(cuts))) or any(not 0<i<n for i in cuts):raise ValueError('Valid unique ordered internal cuts required')
    value=partition(weights,len(cuts)+1);bounds=(0,*cuts,n)
    numerator=fsum(weights[j][i-j-1] for j,i in zip(bounds,bounds[1:]));logp=numerator-value['log_partition']
    if logp>1e-8:raise ArithmeticError('Target mask probability above one')
    selected=set(cuts);brier=fsum((p-int(i in selected))**2 for i,p in enumerate(value['marginals'],1))
    return dict(**value,log_numerator=numerator,log_probability=logp,bits=-logp/log(2),brier_sum=brier)
