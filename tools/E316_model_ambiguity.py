"""Model-relative exact/approximate joins; never semantic confidence."""
from fractions import Fraction as F
from math import exp,log,isfinite
from src.statistics.log_domain_reverse_evidence import rational_log

def exact_join(winning,evidence):
 if evidence<0 or winning<0 or winning>evidence:raise ValueError('invalid exact mass/evidence')
 if not evidence:return dict(supported=False,maximum_word_posterior=None,conditional_optimal_decision_error=None)
 if not winning:raise ValueError('positive evidence requires positive word maximum')
 p=winning/evidence;return dict(supported=True,maximum_word_posterior=p,conditional_optimal_decision_error=1-p,exact_model_conditional_not_semantic_confidence=True)

def log_join(winning,log_evidence):
 if winning<=0 or not isfinite(log_evidence):raise ValueError('positive exact numerator and finite logevidence required')
 lp=rational_log(winning)-log_evidence;p=exp(lp);assert p<=1+1e-8
 inv=exp(-lp) if -lp<700 else None
 return dict(supported=True,log_maximum_word_posterior=lp,maximum_word_posterior_display=p,conditional_optimal_decision_error_display=1-p,minentropy_bits_display=-lp/log(2),reciprocal_maximum_probability_display=inv,posterior_display_underflow=bool(not p),reciprocal_display_overflow=inv is None,rounding_outside_unit_interval=p>1,arithmetic='EXACT_NUMERATOR_BINARY64_LOG_DENOMINATOR_APPROXIMATE',no_certified_posterior_error_or_semantic_confidence=True)
