"""Feasibility of one common or group-specific mixture of two complete laws."""
from math import fsum, log2
import numpy as np
from scipy.optimize import linprog

NAMES = ("unfamiliar", "exact", "substitution", "indel", "adjacent_exact")
MARGINS = np.array((.02, .002, .005, .005, .002))
GUARD = 1e-6


def common_interval(offset, changes):
    low, high = 0., 1.
    for b, slope in zip(offset, changes, strict=True):
        if abs(slope) < 1e-14:
            if abs(b) > 1. + 1e-12:
                return None
            continue
        ends = sorted(((-1-b)/slope, (1-b)/slope))
        low, high = max(low, ends[0]), min(high, ends[1])
    return [float(low), float(high)] if high >= low else None


def geometry(observed, profile, edit, flexible=False, audit=False):
    observed, profile, edit = (np.asarray(x, dtype=float) for x in (observed,profile,edit))
    assert observed.shape == profile.shape == edit.shape
    n, k = observed.shape
    assert n and k == len(MARGINS) and all(np.isfinite(a).all() for a in (observed,profile,edit))
    offset = (edit-observed).mean(axis=0)/MARGINS
    step = ((profile-edit)/MARGINS).T/n
    if not flexible:
        step = step.sum(axis=1, keepdims=True)
    g = step.shape[1]
    # Chebyshev distance in units of the prespecified scientific margins.
    constraint = np.column_stack((np.vstack((step,-step)), -np.ones(2*k)))
    p = linprog([0.]*g+[1.], A_ub=constraint, b_ub=np.r_[-offset,offset],
                bounds=[(0.,1.)]*g+[(0.,None)], method="highs")
    assert p.success
    weights = np.clip(p.x[:-1],0.,1.)
    if audit:
        # Solve the support-function dual independently. z_g <= min(0,u.D_g).
        norms = np.r_[np.ones(2*k),np.zeros(g)]
        blocks = np.column_stack((-step.T,step.T,np.eye(g)))
        dual = linprog(np.r_[-offset,offset,-np.ones(g)],
                       A_ub=np.vstack((norms,blocks)), b_ub=np.r_[1.,np.zeros(g)],
                       bounds=[(0.,None)]*(2*k)+[(None,0.)]*g, method="highs-ds")
        assert dual.success
        u = dual.x[:k] - dual.x[k:2*k]
    else:
        m = p.ineqlin.marginals
        u = m[k:] - m[:k]
    u = u / max(1.,sum(abs(u)))
    residual = offset + step@weights
    upper = max(abs(residual))
    lower = max(0.,float(offset@u+np.minimum(0.,u@step).sum()))
    assert -1e-9 <= upper-lower < 2e-7
    status = "EXCLUDED" if lower>1+GUARD else "ATTAINABLE" if upper<1-GUARD else "BOUNDARY"
    interval = None if flexible else common_interval(offset,step[:,0])
    if not flexible and status!="BOUNDARY":
        assert (interval is not None) == (status=="ATTAINABLE")
    return dict(status=status,lower=float(lower),upper=float(upper),weights=weights.tolist(),
                support_direction=u.tolist(),residual=residual.tolist(),common_interval=interval)


def group_forecasts(profile,edit,n):
    """Equal prior over whole physical-group laws, observed group order integrated."""
    assert n>0 and all(np.isfinite([profile,edit]))
    high=max(profile,edit)
    mixture=high+log2(1+2.**(-abs(profile-edit)))-1.
    assert high-1-1e-9 <= mixture <= high+1e-9
    return dict(words=n,profile_bits=profile,edit_bits=edit,mixture_bits=mixture,
                profile_minus_edit=(profile-edit)/n,mixture_minus_profile=(mixture-profile)/n,
                mixture_minus_edit=(mixture-edit)/n)
