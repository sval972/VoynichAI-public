"""Complete-observation likelihood comparison of two declared proper models.

Equal label priors give a closed-model-set posterior, not semantic confidence.
"""
from fractions import Fraction as F
from math import log2


def compare_probabilities(canonical,raw):
    a,b=F(canonical),F(raw)
    if not 0<=a<=1 or not 0<=b<=1:raise ValueError('complete-observation probabilities required')
    bits=lambda p:log2(p.denominator)-log2(p.numerator) if p else None
    ca,rb=bits(a),bits(b)
    status='BOTH_ZERO' if not a and not b else 'CANONICAL_ZERO' if not a else 'RAW_ZERO' if not b else 'FINITE'
    return dict(canonical_probability=a,RAW_probability=b,canonical_nll_bits=ca,RAW_nll_bits=rb,comparison_status=status,canonical_gain_bits=rb-ca if a and b else None,canonical_model_posterior_equal_labels=a/(a+b) if a+b else None)
