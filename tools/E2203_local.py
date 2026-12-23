"""Independent source-count matrices and fixed page-shared rate mixtures."""
from collections import Counter
from math import fsum,log2
import numpy as np
from tools import E2202_source as established

def components(text,q,pool,onsets,persistences,audit=False):
    assert text and len(text)==len(q) and len(onsets)==len(persistences)>0
    if not audit:
        return np.array([established.filter_counts(text,q,pool,t,r)
            for t,r in zip(onsets,persistences,strict=True)])
    return matrix_components(text,q,pool,onsets,persistences)

def matrix_components(text,q,pool,onsets,persistences):
    """Apply independently assembled positive three-state transition matrices."""
    t,r=np.array(onsets),np.array(persistences)
    assert np.min(t)>=0 and np.max(t)<1 and np.min(r)>=0 and np.max(r)<=1
    if not pool:
        return np.tile(np.log2(q),(len(t),1))
    letters=[c for c,_ in pool]
    links=[bool(flag and j+1<len(pool)) for j,(_,flag) in enumerate(pool)]
    single=Counter(letters)
    single_out=Counter(letters[j] for j in range(len(pool)) if links[j])
    pair=Counter((letters[j],letters[j+1]) for j in range(len(pool)-1) if links[j])
    pair_out=Counter((letters[j],letters[j+1]) for j in range(len(pool)-1) if links[j] and links[j+1])
    triple=Counter((letters[j],letters[j+1],letters[j+2]) for j in range(len(pool)-2) if links[j] and links[j+1])
    state=np.zeros((len(t),3))
    state[:,0]=1.
    result=[]
    for j,(c,probability) in enumerate(zip(text,q,strict=True)):
        previous=text[j-1] if j else None
        before=text[j-2] if j>1 else None
        one=pair[previous,c]/single_out[previous] if single_out[previous] else 0.
        many=triple[before,previous,c]/pair_out[before,previous] if pair_out[before,previous] else 0.
        continuing=r*pair_out[previous,c]/pair[previous,c] if pair[previous,c] else np.zeros(len(t))
        matrix=np.zeros((len(t),3,3))
        matrix[:,0,0]=(1-t)*probability+t*(single[c]-r*single_out[c])/len(pool)
        matrix[:,1,0]=t*r*single_out[c]/len(pool)
        matrix[:,0,1]=one*(1-continuing)
        matrix[:,0,2]=many*(1-continuing)
        matrix[:,2,1]=one*continuing
        matrix[:,2,2]=many*continuing
        assert matrix.min()>=0
        following=np.einsum("kij,kj->ki",matrix,state)
        scale=following.sum(axis=1)
        assert scale.min()>0
        state=following/scale[:,None]
        assert np.max(np.abs(state.sum(axis=1)-1))<1e-12
        result.append(np.log2(scale))
    return np.array(result).T

def log_sum(values,audit=False):
    if audit:
        peak=max(values)
        return peak+log2(fsum(2**(v-peak) for v in values))
    return float(np.logaddexp2.reduce(values))

def consume(weights,increments,audit=False):
    """Normalize after a paid segment while keeping the page's rate component."""
    combined=weights+increments
    probability=log_sum(combined,audit)
    following=combined-probability
    assert abs(log_sum(following,audit))<1e-10
    return probability,following
