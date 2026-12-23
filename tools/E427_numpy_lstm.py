"""Scalar-state NumPy reference for ordinary IFGO LSTM, independent of Torch."""
import numpy as np
def direction(x,weight_ih,weight_hh,bias_ih,bias_hh,reverse=False):
    x=np.asarray(x,dtype=np.float64);wi=np.asarray(weight_ih,dtype=np.float64);wh=np.asarray(weight_hh,dtype=np.float64);bi=np.asarray(bias_ih,dtype=np.float64);bh=np.asarray(bias_hh,dtype=np.float64)
    if x.ndim!=2 or wi.ndim!=2 or wh.ndim!=2 or wh.shape[0]%4:raise ValueError('Invalid ranks/gates')
    hidden=wh.shape[1]
    if wi.shape!=(4*hidden,x.shape[1]) or wh.shape!=(4*hidden,hidden) or bi.shape!=(4*hidden,) or bh.shape!=(4*hidden,):raise ValueError('Invalid shapes')
    if not all(np.isfinite(a).all() for a in [x,wi,wh,bi,bh]):raise ValueError('Nonfinite input')
    h=np.zeros(hidden,dtype=np.float64);c=h.copy();out=np.empty((len(x),hidden),dtype=np.float64)
    order=range(len(x)-1,-1,-1) if reverse else range(len(x))
    for t in order:
        gates=wi@x[t]+wh@h+bi+bh;i,f,g,o=np.split(gates,4)
        sigmoid=lambda a:np.exp(-np.logaddexp(0,-a))
        c=sigmoid(f)*c+sigmoid(i)*np.tanh(g);h=sigmoid(o)*np.tanh(c);out[t]=h
    return out
def bidi(x,params):
    def one(suffix):return direction(x,*(params[k+'_l0'+suffix] for k in ['weight_ih','weight_hh','bias_ih','bias_hh']),reverse=bool(suffix))
    return np.concatenate([one(''),one('_reverse')],axis=1)
