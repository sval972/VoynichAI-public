"""Separately orchestrated context reader objective and clipped Adam replay."""
import math
import torch
import torch.nn.functional as F
from src.imaging.context_pixel_reader import functional_context

def replay_context_update(context,X,P,A,target):
 target=list(target);T=X.shape[-1]//2
 if any(type(k) is not int or not 1<=k<32 for k in target) or T<len(target)+sum(a==b for a,b in zip(target,target[1:])):raise ValueError('Feasible bounded opaque sequence required')
 A.zero_grad(set_to_none=True);Z=functional_context(context,X,P).to('cpu',dtype=torch.float64);loss=F.ctc_loss(Z.log_softmax(1).reshape(T,1,32),torch.tensor(target,dtype=torch.long),torch.tensor([T]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)*(1/len(target) if target else 4/T)
 if not torch.isfinite(loss):raise ValueError('Finite loss required')
 loss.backward();norm=float(torch.sqrt(sum(torch.sum(p.grad.double()*p.grad.double()) for p in P.values())).detach().cpu())
 if not math.isfinite(norm):raise ValueError('Finite gradient required')
 if norm>5:
  for p in P.values():p.grad.mul_(5/norm)
 A.step();return float(loss.detach()),norm

def seed_parameters(seed=190003):
 import numpy as np
 rng=np.random.default_rng(seed);P={}
 for n,inc,out in ((1,1,8),(2,8,16),(3,16,16)):
  P[f'conv{n}.weight']=rng.normal(0,1/math.sqrt(inc*9),(out,inc,3,3)).astype(np.float32);P[f'conv{n}.bias']=np.zeros(out,dtype=np.float32)
 P['head.weight']=rng.normal(0,1/math.sqrt(128),(32,128)).astype(np.float32);P['head.bias']=np.zeros(32,dtype=np.float32)
 return P
