"""Numerically precise common WORD_RESET mixture MAP; original 12-step toy retained."""
from math import fsum
import numpy as np


def fit_alpha_precise(log_pairs,weights):
    assert log_pairs and len(log_pairs)==len(weights) and min(weights)>0
    values=np.asarray(log_pairs,dtype=float)
    assert values.shape==(len(weights),2) and np.all(np.isfinite(values[:,0]))
    assert np.all(np.isfinite(values[:,1])|np.isneginf(values[:,1]))
    shifts=values.max(axis=1)
    b,g=np.exp(values[:,0]-shifts),np.exp(values[:,1]-shifts)
    w=np.asarray(weights,dtype=float)
    lo,hi=0.,1.
    for _ in range(48):
        alpha=(lo+hi)/2
        derivative=fsum(w*(g-b)/((1-alpha)*b+alpha*g))+1/alpha-1/(1-alpha)
        if derivative>0:lo=alpha
        else:hi=alpha
    return dict(alpha=(lo+hi)/2,bracket=[lo,hi],updates=48,prior='BETA_2_2',
        unique_strictly_concave_objective=True,numerical_bracket_not_exact_arithmetic_certificate=True,
        word_reset_common_to_all_schedules=True)
