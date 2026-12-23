"""Independent Fraction transitions and coarse-grid outward rounding."""
from fractions import Fraction
from tools.E695_independent_literal_oracle import IndependentPrior

def floor_fraction(x):return x.numerator//x.denominator
def ceil_fraction(x):return -((-x.numerator)//x.denominator)

def grid(states,exponent,bits):
    largest=max(v[1] for v in states.values())
    if largest==0:return dict(states),exponent
    shift=largest.bit_length()-bits;quantum=Fraction(2**shift) if shift>=0 else Fraction(1,2**(-shift));result={}
    for context,(lo,hi) in states.items():result[context]=(floor_fraction(Fraction(lo)/quantum),ceil_fraction(Fraction(hi)/quantum))
    return result,exponent+shift

class FractionGridOracle:
    def __init__(self,model):
        self.direct=IndependentPrior(model);self.model=model;self.probabilities={}
    def probability(self,context,symbol):
        pair=(context,symbol)
        if pair not in self.probabilities:self.probabilities[pair]=Fraction(10*self.direct.counts.get(context,{}).get(symbol,0)+1,10*self.direct.totals.get(context,0)+len(self.model['alphabet']))
        return self.probabilities[pair]
    def bound(self,text,bits=256):
        assert text and ' ' not in text and type(bits) is int and 8<=bits<=4096;states,exponent=grid({('<BOS>','<BOS>'):(1,1)},0,bits);peak=1;maxbits=bits
        for pos,c in enumerate(text):
            incoming={}
            for context,(lo,hi) in states.items():
                for emission in ([c] if pos==0 else [c,' '+c]):
                    probability=Fraction(1);ctx=context
                    for symbol in emission:probability*=self.probability(ctx,symbol);ctx=(ctx[1],symbol)
                    lower=floor_fraction(Fraction(lo)*probability);upper=ceil_fraction(Fraction(hi)*probability);a,b=incoming.get(ctx,(0,0));incoming[ctx]=(a+lower,b+upper)
            states,exponent=grid(incoming,exponent,bits);peak=max(peak,len(states));maxbits=max(maxbits,max(v[1].bit_length() for v in states.values()))
        lower=upper=0
        for ctx,(lo,hi) in states.items():
            weight=self.probability(ctx,'<EOS>');lower+=floor_fraction(Fraction(lo)*weight);upper+=ceil_fraction(Fraction(hi)*weight)
        final,exponent=grid({None:(lower,upper)},exponent,bits);lo,hi=final[None];maxbits=max(maxbits,hi.bit_length());return dict(lower_integer=lo,upper_integer=hi,binary_exponent=exponent,precision_bits=bits,observed_letters=len(text),peak_forward_states=peak,maximum_mantissa_bits=maxbits,all_rounding_outward=True,no_dictionary_used=True,no_floating_comparison=True)
