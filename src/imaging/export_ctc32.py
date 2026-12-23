"""Distinct bounded emission/target contract for 32 literal export classes."""
import math
import numpy as np
from src.corpus.punctuation_export import ALPHABET32
from src.imaging.ctc_numpy import loss_gradient,greedy_decode,edit_distance
from src.imaging.export_prefix_beam32 import prefix_beam_export32
from src.imaging.nonlinear_ctc import JointAdam

def initialize32(input_width=41,hidden=64,seed=20261003):
 if type(input_width) is not int or type(hidden) is not int or not 2<=input_width<=256 or not 1<=hidden<=128:raise ValueError('Bounded export32 initialization dimensions required')
 rng=np.random.default_rng(seed);W1=rng.normal(0,1/math.sqrt(input_width-1),(input_width,hidden));W1[-1]=0;W2=rng.normal(0,1/math.sqrt(hidden),(hidden+1,32));W2[-1]=0;return dict(W1=W1,W2=W2)

def forward32(X,parameters):
 X=np.asarray(X,dtype=np.float64);W1=np.asarray(parameters['W1'],dtype=np.float64);W2=np.asarray(parameters['W2'],dtype=np.float64)
 if X.ndim!=2 or not 1<=len(X)<=512 or W1.ndim!=2 or W2.ndim!=2 or X.shape[1]!=W1.shape[0] or not 2<=W1.shape[0]<=256 or not 1<=W1.shape[1]<=128 or W2.shape!=(W1.shape[1]+1,32):raise ValueError('Frozen export32 dimensions required')
 if not all(np.all(np.isfinite(a)) for a in (X,W1,W2)) or not np.all(X[:,-1]==1):raise ValueError('Finite arrays/constant input bias required')
 h=np.tanh(X@W1);extended=np.column_stack([h,np.ones(len(X))]);logits=extended@W2
 if not np.all(np.isfinite(logits)) or np.max(np.abs(logits))>10000:raise ValueError('Bounded finite export32 scores required')
 return logits,h,extended

def loss_gradient32(logits,target):
 a=np.asarray(logits,dtype=np.float64)
 if a.ndim!=2 or a.shape[1]!=32 or a.shape[0]>512 or not np.all(np.isfinite(a)) or (a.size and np.max(np.abs(a))>10000):raise ValueError('Finite T<=512/C32 bounded scores required')
 target=list(target)
 if any(not isinstance(n,(int,np.integer)) or isinstance(n,(bool,np.bool_)) or not 1<=n<32 for n in target):raise ValueError('Literal nonblank export32 labels required')
 return loss_gradient(a,target)

def objective32(X,parameters,target,empty_multiplier=4):
 if type(empty_multiplier) is not int or empty_multiplier not in (1,4):raise ValueError('Fixed empty multiplier1or4 required')
 a,h,e=forward32(X,parameters);loss,g=loss_gradient32(a,target);normalizer=len(target) if len(target) else len(X);g=g/normalizer;G2=e.T@g;G1=np.asarray(X).T@((g@parameters['W2'][:-1].T)*(1-h*h));coef=empty_multiplier if not len(target) else 1
 return coef*(loss/normalizer),dict(W1=coef*G1,W2=coef*G2)

def encode32(codepoints):
 mapping={n:i for i,n in enumerate(ALPHABET32) if n is not None};result=[]
 for n in codepoints:
  if not isinstance(n,(int,np.integer)) or isinstance(n,(bool,np.bool_)) or n not in mapping:raise ValueError('Outside literal export32 alphabet')
  result.append(mapping[n])
 return result

def decode32(labels):
 if any(not isinstance(n,(int,np.integer)) or isinstance(n,(bool,np.bool_)) or not 1<=n<32 for n in labels):raise ValueError('Invalid literal export32 label')
 return [ALPHABET32[n] for n in labels]

def score32(row,parameters,mode):
 a,_,_=forward32(row['features'],parameters)
 if mode=='greedy':pred=greedy_decode(a);beam=None
 elif mode=='beam32':beam=prefix_beam_export32(a,32);pred=beam['labels']
 else:raise ValueError('Frozen greedy/beam32 mode required')
 target=row['target_labels'];reference_loss=loss_gradient32(a,target)[0];selected=-loss_gradient32(a,pred)[0]
 if beam is not None and beam['stored_log_probability']>selected+1e-8:raise ValueError('Invalid stored posterior bound')
 return dict(index=row['index'],role=row['role'],mode=mode,target_codepoints=decode32(target),predicted_codepoints=decode32(pred),target_length=len(target),decoded_length=len(pred),edit_errors=edit_distance(target,pred),reference_CTC_loss=reference_loss,exact_selected_log_probability=selected,beam=beam)
