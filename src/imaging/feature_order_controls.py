"""Order/mean counterfactuals of frozen emissions, not reconstructions of handwriting."""
import hashlib
import numpy as np

def feature_control(X,kind,index,draw=None):
 X=np.asarray(X)
 if X.ndim!=2 or not len(X) or not np.all(np.isfinite(X)) or not np.all(X[:,-1]==1):raise ValueError('nonempty finite features with constant bias required')
 T=len(X)
 if kind=='original':order=np.arange(T)
 elif kind=='reverse':order=np.arange(T-1,-1,-1)
 elif kind=='rotate':order=np.roll(np.arange(T),T//2)
 elif kind=='permutation':
  if not isinstance(draw,int) or not 0<=draw<20:raise ValueError('draw0..19required')
  seed=int.from_bytes(hashlib.sha256(f'E146-v1|{draw}|{index}'.encode('utf-8')).digest()[:8],'big');order=np.random.default_rng(seed).permutation(T)
 elif kind=='mean':return np.repeat(X.mean(axis=0)[None,:],T,axis=0),None
 else:raise ValueError('unknown control')
 return X[order].copy(),order.tolist()
