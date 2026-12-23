"""Independent transposed-edge vector recursion; original count/weight oracle reused."""
import numpy as np
from math import log,fsum,isfinite
def evaluate(weights,cuts):
    n=len(weights);k=len(cuts)+1
    # Incoming[end,start] is deliberately opposite production's [start,end].
    incoming=np.full((n+1,n+1),-np.inf)
    for a,row in enumerate(weights):
        for offset,value in enumerate(row,1):incoming[a+offset,a]=value
    def rowsum(a):
        high=np.max(a,axis=1);valid=np.isfinite(high);safe=np.where(valid,high,0.)
        scaled=np.exp(a-safe[:,None]);total=np.sum(scaled,axis=1)
        out=np.full(len(high),-np.inf);out[valid]=np.log(total[valid])+high[valid]
        return out
    prefix=[np.full(n+1,-np.inf)];prefix[0][0]=0.
    suffix=[np.full(n+1,-np.inf)];suffix[0][n]=0.
    for _ in range(k):
        suffix.append(rowsum(incoming.T+suffix[-1][None,:]))
        prefix.append(rowsum(incoming+prefix[-1][None,:]))
    z=float(suffix[k][0]);assert isfinite(z) and abs(z-float(prefix[k][n]))<=1e-8
    marginals=[]
    for i in range(1,n):
        ps=[float(prefix[t][i]+suffix[k-t][i]-z) for t in range(1,k)]
        marginals.append(fsum(np.exp(ps).tolist()))
    residual=abs(fsum(marginals)-(k-1));assert residual<=1e-8
    bounds=(0,*cuts,n);numerator=fsum(weights[a][b-a-1] for a,b in zip(bounds,bounds[1:]));lp=numerator-z
    return dict(log_partition=z,marginals=marginals,expected_cut_residual=residual,log_numerator=numerator,log_probability=lp,
        bits=-lp/log(2),brier_sum=fsum((p-int(i in cuts))**2 for i,p in enumerate(marginals,1)))
