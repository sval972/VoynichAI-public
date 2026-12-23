"""Small nonlinear emissions with explicit real-label and empty-input objectives."""
import math
import numpy as np
from src.imaging.ctc_numpy import loss_gradient

def initialize(input_width=41,hidden=64,classes=30,seed=20261002):
 if not 2<=input_width<=256 or not 1<=hidden<=128 or not 1<=classes<=30:raise ValueError('initialization dimensions exceed caps')
 rng=np.random.default_rng(seed);W1=rng.normal(0,1/math.sqrt(input_width-1),(input_width,hidden));W1[-1]=0;W2=rng.normal(0,1/math.sqrt(hidden),(hidden+1,classes));W2[-1]=0;return dict(W1=W1,W2=W2)

def forward(X,parameters):
 X=np.asarray(X,dtype=np.float64);W1=np.asarray(parameters['W1'],dtype=np.float64);W2=np.asarray(parameters['W2'],dtype=np.float64)
 if X.ndim!=2 or not len(X) or W1.ndim!=2 or W2.ndim!=2 or X.shape[1]!=W1.shape[0] or W2.shape[0]!=W1.shape[1]+1 or not 1<=W2.shape[1]<=30:raise ValueError('invalid emission dimensions')
 if not all(np.all(np.isfinite(a)) for a in (X,W1,W2)) or not np.all(X[:,-1]==1):raise ValueError('finite arrays/constant input bias required')
 hidden=np.tanh(X@W1);extended=np.column_stack([hidden,np.ones(len(X))]);return extended@W2,hidden,extended

def objective_gradients(X,parameters,target):
 logits,hidden,extended=forward(X,parameters);loss,g=loss_gradient(logits,target);normalizer=len(target) if len(target) else len(X);g=g/normalizer;G2=extended.T@g;G1=np.asarray(X).T@((g@parameters['W2'][:-1].T)*(1-hidden*hidden));return loss/normalizer,dict(W1=G1,W2=G2)

class JointAdam:
 def __init__(self,parameters):self.m={k:np.zeros_like(v) for k,v in parameters.items()};self.v={k:np.zeros_like(v) for k,v in parameters.items()};self.steps=0
 def update(self,parameters,gradients):
  if set(parameters)!=set(gradients) or set(parameters)!=set(self.m):raise ValueError('parameter/gradient keys differ')
  grads={k:np.asarray(g,dtype=np.float64).copy() for k,g in gradients.items()}
  if any(g.shape!=parameters[k].shape or not np.all(np.isfinite(g)) for k,g in grads.items()):raise ValueError('invalid gradient')
  norm=math.sqrt(sum(float(np.sum(g*g)) for g in grads.values()))
  if norm>5:grads={k:g*(5/norm) for k,g in grads.items()}
  self.steps+=1
  for k,g in grads.items():
   self.m[k]=.9*self.m[k]+.1*g;self.v[k]=.999*self.v[k]+.001*g*g;mh=self.m[k]/(1-.9**self.steps);vh=self.v[k]/(1-.999**self.steps);parameters[k]-=.01*mh/(np.sqrt(vh)+1e-8)
  return norm
