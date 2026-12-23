"""Proposed exception only: normalize exact rational priors, unchanged science.

No native source is opened by this module. The failed E1176 code stays frozen.
"""
import math
import re
from fractions import Fraction
from types import SimpleNamespace
from src.statistics import lexical_successor as producer
from tools import lexical_successor_oracle as auditor


def production_prior(value):
    if isinstance(value, str):
        if len(value)>128 or re.fullmatch(r'[0-9]+/[1-9][0-9]*', value) is None:
            raise ValueError('Only explicit unsigned exact numerator/denominator')
        value=float(Fraction(value))
    if type(value) not in (int,float) or not math.isfinite(value) or not 0<value<1:
        raise ValueError('Prior must be finite and strictly between zero and one')
    return float(value)


def audit_prior(value):
    if type(value) is str:
        pieces=value.split('/')
        if len(value)>128 or len(pieces)!=2:
            raise ValueError('Malformed prior')
        left,right=pieces
        if not left or not right or any(c not in '0123456789' for c in left+right) or right[0]=='0':
            raise ValueError('Malformed numerator or denominator')
        n,d=int(left),int(right)
        if not 0<n<d:raise ValueError('Outside unit interval')
        value=n/d
    if type(value) not in (int,float) or not math.isfinite(value) or value<=0 or value>=1:
        raise ValueError('Invalid prior')
    return float(value)


class ProductionState(producer.State):
    def __init__(self,tables,kernels,prior_A):
        super().__init__(tables,kernels,production_prior(prior_A))


class AuditState(auditor.State):
    def __init__(self,tables,kernels,prior_A):
        super().__init__(tables,kernels,audit_prior(prior_A))


def engine(audit=False):
    original=auditor if audit else producer
    return SimpleNamespace(__name__='exact_prior_auditor' if audit else 'exact_prior_producer',
                           fit=original.fit,Kernel=original.Kernel,
                           State=AuditState if audit else ProductionState,
                           bootstrap=original.bootstrap)
