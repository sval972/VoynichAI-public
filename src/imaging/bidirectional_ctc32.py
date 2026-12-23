"""Bounded, ordinary bidirectional tanh emissions for the literal32 CTC alphabet.

The final constant feature supplies recurrent biases. This is established RNN
architecture, not a decipherment, glyph-truth or novel-algorithm claim.
"""
import math
import numpy as np
from src.imaging.ctc_numpy import loss_gradient

KEYS=('Wf','Uf','Wb','Ub','Wo')


def initialize_bidirectional32(input_width,hidden,seed):
    if type(input_width) is not int or not 2<=input_width<=256 or type(hidden) is not int or not 1<=hidden<=32 or type(seed) is not int or not 0<=seed<2**32:
        raise ValueError('Bounded integer input/hidden dimensions and seed required')
    rng=np.random.default_rng(seed)
    P={}
    for direction in ('f','b'):
        P['W'+direction]=rng.normal(0,1/math.sqrt(input_width-1),(input_width,hidden))
        P['W'+direction][-1]=0
        P['U'+direction]=rng.normal(0,.1/math.sqrt(hidden),(hidden,hidden))
    P['Wo']=rng.normal(0,1/math.sqrt(2*hidden),(2*hidden+1,32));P['Wo'][-1]=0
    return P


def validate(X,P):
    X=np.asarray(X,dtype=np.float64)
    if X.ndim!=2 or not 1<=len(X)<=512 or not 2<=X.shape[1]<=256 or not np.all(np.isfinite(X)) or np.max(np.abs(X))>10000 or not np.all(X[:,-1]==1):
        raise ValueError('Bounded finite feature matrix with constant bias required')
    if set(P)!=set(KEYS):raise ValueError('Exact recurrent parameter keys required')
    A={k:np.asarray(P[k],dtype=np.float64) for k in KEYS}
    if A['Wf'].ndim!=2:raise ValueError('Two-dimensional input weights required')
    D,H=A['Wf'].shape
    if D!=X.shape[1] or not 1<=H<=32 or A['Wb'].shape!=(D,H) or A['Uf'].shape!=(H,H) or A['Ub'].shape!=(H,H) or A['Wo'].shape!=(2*H+1,32):
        raise ValueError('Consistent bounded bidirectional dimensions required')
    if any(not np.isfinite(a).all() or np.max(np.abs(a))>10000 for a in A.values()):raise ValueError('Bounded finite weights required')
    return X,A,H


def forward_bidirectional32(X,P):
    X,P,H=validate(X,P);T=len(X);hf=np.zeros((T,H));hb=np.zeros((T,H));state=np.zeros(H)
    input_f=X@P['Wf'];input_b=X@P['Wb']
    for t in range(T):state=np.tanh(input_f[t]+state@P['Uf']);hf[t]=state
    state=np.zeros(H)
    for t in range(T-1,-1,-1):state=np.tanh(input_b[t]+state@P['Ub']);hb[t]=state
    extended=np.concatenate((hf,hb,np.ones((T,1))),axis=1)
    return extended@P['Wo'],(X,hf,hb,extended)


def backward_bidirectional32(logit_gradient,cache,P):
    X,hf,hb,extended=cache;X,P,H=validate(X,P);g=np.asarray(logit_gradient,dtype=np.float64)
    if g.shape!=(len(X),32) or not np.isfinite(g).all():raise ValueError('Finite matching logit gradient required')
    if hf.shape!=(len(X),H) or hb.shape!=(len(X),H) or extended.shape!=(len(X),2*H+1) or not all(np.isfinite(v).all() for v in (hf,hb,extended)):raise ValueError('Invalid cached states')
    hidden=g@P['Wo'][:-1].T;df=np.zeros_like(hf);db=np.zeros_like(hb);carry=np.zeros(H)
    for t in range(len(X)-1,-1,-1):
        df[t]=(hidden[t,:H]+carry)*(1-hf[t]**2);carry=df[t]@P['Uf'].T
    carry=np.zeros(H)
    for t in range(len(X)):
        db[t]=(hidden[t,H:]+carry)*(1-hb[t]**2);carry=db[t]@P['Ub'].T
    gradients=dict(Wf=X.T@df,Uf=hf[:-1].T@df[1:],Wb=X.T@db,Ub=hb[1:].T@db[:-1],Wo=extended.T@g)
    input_gradient=df@P['Wf'].T+db@P['Wb'].T
    if not all(np.isfinite(v).all() for v in gradients.values()) or not np.isfinite(input_gradient).all():raise ValueError('Nonfinite recurrent gradient')
    return gradients,input_gradient


def objective_bidirectional32(X,P,target,empty_coefficient=4):
    if not np.isscalar(empty_coefficient) or not np.isfinite(empty_coefficient) or empty_coefficient<=0:raise ValueError('Positive finite empty coefficient required')
    logits,cache=forward_bidirectional32(X,P);loss,g=loss_gradient(logits,target);normalizer=len(target) if len(target) else len(X);factor=1 if len(target) else float(empty_coefficient)
    gradients,_=backward_bidirectional32(g*(factor/normalizer),cache,P)
    return loss*(factor/normalizer),gradients


def parameter_count_bidirectional32(input_width,hidden):
    P=initialize_bidirectional32(input_width,hidden,0)
    return sum(a.size for a in P.values())
