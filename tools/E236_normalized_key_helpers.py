"""Paired character-factor intervention with unchanged requests and starts."""
from fractions import Fraction as F

def scale_weights(weights,scale=F(1,23)):
    if isinstance(scale,bool) or not isinstance(scale,(int,F)) or scale<=0:raise ValueError('positive exact common factor')
    if not isinstance(weights,dict) or set(weights)!={'LA','EN'}:raise ValueError('two fixed declared profiles')
    out={}
    for model,w in weights.items():
        if not isinstance(w,dict) or not w or any(isinstance(v,bool) or not isinstance(v,(int,F)) or v<=0 for v in w.values()):raise ValueError('positive exact factors')
        out[model]={p:F(v)*scale for p,v in w.items()}
    return out
