"""Sufficient fixed-prior exclusions; these are not tight optimality claims."""
from fractions import Fraction as F
from math import isfinite
import sys

def exclusion(truth,words,prior,signatures,tie=1e-12,sum_allowance=1e-10,gap_margin=1e-14):
    if not words:
        return dict(excluded=True,reason='TRUTH_OUTSIDE_SUPPORT',competitor=None,prior_ratio=None,candidate_count=0,class_size=0,dominance_gap_lower_bound=None)
    if len(set(words))!=len(words) or any(w not in prior or prior[w]<=0 or w not in signatures for w in words):raise ValueError('complete unique candidates with positive priors/signatures required')
    if any(not isfinite(v) or v<0 for v in [tie,sum_allowance,gap_margin]):raise ValueError('finite nonnegative numerical allowances required')
    if truth not in words:
        return dict(excluded=True,reason='TRUTH_OUTSIDE_SUPPORT',competitor=None,prior_ratio=None,candidate_count=len(words),class_size=0,dominance_gap_lower_bound=None)
    same=[w for w in words if signatures[w]==signatures[truth]]
    competitor=min(same,key=lambda w:(-F(prior[w]),w));ratio=F(prior[competitor])/F(prior[truth])
    floor=(1-sum_allowance)/len(words)-tie
    conservative_ratio=float(ratio)*(1-16*sys.float_info.epsilon)
    gap=(conservative_ratio-1)*floor
    if ratio==1 and competitor<truth:reason='EQUAL_PRIOR_EARLIER_SPELLING';excluded=True
    elif ratio>1 and floor>0 and gap>tie+gap_margin:reason='STRICT_PRIOR_DOMINANCE';excluded=True
    else:reason='NOT_EXCLUDED_BY_SIGNATURE';excluded=False
    return dict(excluded=excluded,reason=reason,competitor=competitor if excluded else None,prior_ratio=ratio if excluded else None,candidate_count=len(words),class_size=len(same),dominance_gap_lower_bound=gap if ratio>1 else None)
