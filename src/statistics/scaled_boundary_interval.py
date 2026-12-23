"""Outward-rounded missing-space likelihood bounds, without floating decisions."""
from fractions import Fraction
from src.statistics.exact_char_prior import ExactCharPrior,EOS

def precision_check(bits):
    if type(bits) is not int or not 8<=bits<=4096:raise ValueError('Explicit precision8..4096bits required')

def multiply_outward(pair,numerator,denominator):
    lo,hi=pair
    if any(type(v) is not int for v in [lo,hi,numerator,denominator]) or not 0<=lo<=hi or numerator<0 or denominator<=0:raise ValueError('Nonnegative integer bounds/rational required')
    return lo*numerator//denominator,(hi*numerator+denominator-1)//denominator

def normalize_intervals(states,exponent,bits):
    precision_check(bits)
    if type(exponent) is not int or not states:raise ValueError('Common integer exponent and nonempty state map required')
    for pair in states.values():multiply_outward(pair,1,1)
    upper=max(p[1] for p in states.values())
    if upper==0:return dict(states),exponent
    shift=bits-upper.bit_length()
    if shift>=0:return {c:(lo<<shift,hi<<shift) for c,(lo,hi) in states.items()},exponent-shift
    k=-shift;unit=1<<k;return {c:(lo//unit,(hi+unit-1)//unit) for c,(lo,hi) in states.items()},exponent+k

def interval_fractions(record):
    lo=record['lower_integer'];hi=record['upper_integer'];e=record['binary_exponent'];multiply_outward((lo,hi),1,1)
    if type(e) is not int:raise ValueError('Integer binary exponent required')
    return (Fraction(lo<<e),Fraction(hi<<e)) if e>=0 else (Fraction(lo,1<<(-e)),Fraction(hi,1<<(-e)))

def compare_intervals(a,b):
    for r in [a,b]:
        multiply_outward((r['lower_integer'],r['upper_integer']),1,1)
        if type(r['binary_exponent']) is not int:raise ValueError('Integer exponents required')
    common=min(a['binary_exponent'],b['binary_exponent']);ashift=a['binary_exponent']-common;bshift=b['binary_exponent']-common;alo=a['lower_integer']<<ashift;ahi=a['upper_integer']<<ashift;blo=b['lower_integer']<<bshift;bhi=b['upper_integer']<<bshift
    if alo>bhi:return 'GT'
    if ahi<blo:return 'LT'
    return 'UNRESOLVED_OVERLAP'

class ScaledBoundaryInterval:
    def __init__(self,model):
        self.prior=ExactCharPrior(model)
        if self.prior.order!=2 or ' ' not in self.prior.outcomes:raise ValueError('Order2 with explicit ASCII SPACE required')
        self.letters={c for c in self.prior.outcomes if len(c)==1 and c!=' '}
    def bound(self,text,precision_bits=256):
        precision_check(precision_bits)
        if not isinstance(text,str) or not text or any(c not in self.letters for c in text):raise ValueError('Nonempty supported non-space string required')
        states,exponent=normalize_intervals({self.prior.initial():(1,1)},0,precision_bits);peak=1;maxbits=precision_bits
        for i,c in enumerate(text):
            following={}
            for context,pair in states.items():
                for gap in ([False] if i==0 else [False,True]):
                    ctx,p=self.prior.chunk(context,(' ' if gap else '')+c);lo,hi=multiply_outward(pair,p.numerator,p.denominator);old=following.get(ctx,(0,0));following[ctx]=(old[0]+lo,old[1]+hi)
            states,exponent=normalize_intervals(following,exponent,precision_bits);peak=max(peak,len(states));maxbits=max(maxbits,max(v[1].bit_length() for v in states.values()));assert peak<=2 and maxbits<=precision_bits+1
        lower=upper=0
        for context,pair in states.items():
            p=self.prior.probability(context,EOS);lo,hi=multiply_outward(pair,p.numerator,p.denominator);lower+=lo;upper+=hi
        final,exponent=normalize_intervals({None:(lower,upper)},exponent,precision_bits);lower,upper=final[None];maxbits=max(maxbits,upper.bit_length());assert maxbits<=precision_bits+1
        return dict(lower_integer=lower,upper_integer=upper,binary_exponent=exponent,precision_bits=precision_bits,observed_letters=len(text),peak_forward_states=peak,maximum_mantissa_bits=maxbits,all_rounding_outward=True,no_dictionary_used=True,no_floating_comparison=True)
