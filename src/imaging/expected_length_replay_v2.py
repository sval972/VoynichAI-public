"""E208v2 explicit two-transfer finite-precision replay; original preserved."""
import math,torch
import torch.nn.functional as F
from src.imaging.context_pixel_reader import functional_context

def replay_length_update(X,P,A,target,weight):
 target=list(target);T=X.shape[-1]//2
 if any(type(k) is not int or not 1<=k<32 for k in target) or T<len(target)+sum(a==b for a,b in zip(target,target[1:])):raise ValueError('Feasible opaque target required')
 A.zero_grad(set_to_none=True);G=functional_context('wide',X,P)
 if weight:
  p=G.to('cpu',dtype=torch.float64).softmax(1);expected=(1-p[:,0]).sum()-(p[1:,1:]*p[:-1,1:]).sum()
 Z=G.to('cpu',dtype=torch.float64);ctc=F.ctc_loss(Z.log_softmax(1).reshape(T,1,32),torch.tensor(target,dtype=torch.long),torch.tensor([T]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)*(1/len(target) if target else 4/T)
 if weight:
  ctc=ctc+weight*((expected-len(target))/max(len(target),1))**2
 if not torch.isfinite(ctc):raise ValueError('Finite loss required')
 ctc.backward();norm=float(torch.sqrt(sum(torch.sum(p.grad.double()*p.grad.double()) for p in P.values())).detach().cpu())
 if not math.isfinite(norm):raise ValueError('Finite gradient required')
 if norm>5:
  for p in P.values():p.grad.mul_(5/norm)
 A.step();return float(ctc.detach()),norm
