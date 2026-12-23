"""Independent CHW arithmetic for the exact qualified CATMuS architecture."""
import re
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from tools.E427_numpy_lstm import bidi

def conv_relu(x,weight,bias):
    x=np.asarray(x,dtype=np.float64);weight=np.asarray(weight,dtype=np.float64);bias=np.asarray(bias,dtype=np.float64)
    if x.ndim!=3 or weight.ndim!=4 or weight.shape[1]!=x.shape[0] or bias.shape!=(weight.shape[0],):raise ValueError('Convolution shape mismatch')
    kh,kw=weight.shape[2:]
    if kh%2!=1 or kw%2!=1:raise ValueError('Only odd SAME kernels qualified')
    padded=np.pad(x,((0,0),(kh//2,kh//2),(kw//2,kw//2)))
    windows=sliding_window_view(padded,(kh,kw),axis=(1,2))
    return np.maximum(0,np.einsum('chwkl,ockl->ohw',windows,weight,optimize=True)+bias[:,None,None])

def pool2(x):
    c,h,w=x.shape
    if h<2 or w<2:raise ValueError('Pool timing infeasible')
    return x[:,:h//2*2,:w//2*2].reshape(c,h//2,2,w//2,2).max(axis=(2,4))

def height_to_features(x):
    c,h,w=x.shape
    return x.transpose(1,0,2).reshape(h*c,1,w)

def forward_layers(input_chw,params,vgsl):
    x=np.asarray(input_chw,dtype=np.float64);out={}
    for token in vgsl[1:-1].split()[1:]:
        m=re.search(r'\{(\w+)\}',token)
        if not m:raise ValueError('Unnamed block')
        name=m.group(1);plain=re.sub(r'\{\w+\}','',token)
        if plain.startswith('Cr'):
            if not re.fullmatch(r'Cr\d+,\d+,\d+',plain):raise ValueError('Unsupported convolution block')
            x=conv_relu(x,params[name+'.co.weight'],params[name+'.co.bias'])
        elif plain.startswith('Do'):pass  # declared evaluation-mode identity
        elif plain=='Mp2,2':x=pool2(x)
        elif plain=='S1(1x0)1,3':x=height_to_features(x)
        elif re.fullmatch(r'Lbx\d+',plain):
            if x.shape[1]!=1:raise ValueError('LSTM nonunit height outside qualification')
            prefix=name+'.layer.';p={k[len(prefix):]:v for k,v in params.items() if k.startswith(prefix)};x=bidi(x[:,0,:].T,p).T[:,None,:]
        elif re.fullmatch(r'O1c\d+',plain):
            x=(np.asarray(params[name+'.lin.weight'],dtype=np.float64)@x[:,0,:]+np.asarray(params[name+'.lin.bias'],dtype=np.float64)[:,None])[:,None,:]
        else:raise ValueError('Unsupported block '+plain)
        out[name]=x.copy()
    return out
