"""Exact expected CTC-collapse length; no vocabulary or decoder change."""
import torch

def expected_collapsed_length(logits):
 if not isinstance(logits,torch.Tensor) or logits.ndim!=2 or not 1<=logits.shape[0]<=512 or not 2<=logits.shape[1]<=32 or not logits.is_contiguous() or logits.dtype not in (torch.float32,torch.float64) or not bool(torch.isfinite(logits).all()):raise ValueError('Finite contiguous bounded floating frame logits required')
 p=logits.to(device='cpu',dtype=torch.float64).softmax(1)
 return (1-p[:,0]).sum()-(p[1:,1:]*p[:-1,1:]).sum()

def length_penalty(logits,target_length):
 if type(target_length) is not int or target_length<0 or target_length>logits.shape[0]:raise ValueError('Feasible nonnegative integer target length required')
 return ((expected_collapsed_length(logits)-target_length)/max(target_length,1))**2

def combined_objective(logits,target,weight=.25):
 import torch.nn.functional as F
 if type(weight) not in (float,int) or not 0<=weight<=1:raise ValueError('Bounded coefficient required')
 expected=expected_collapsed_length(logits);T,K=logits.shape;target=list(target)
 if any(type(k) is not int or not 1<=k<K for k in target) or T<len(target)+sum(a==b for a,b in zip(target,target[1:])):raise ValueError('Feasible bounded CTC target required')
 z=logits.to(device='cpu',dtype=torch.float64);ctc=F.ctc_loss(z.log_softmax(1)[:,None,:],torch.tensor(target,dtype=torch.long),torch.tensor([T]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)*(1/len(target) if target else 4/T)
 if weight==0:return ctc
 return ctc+weight*((expected-len(target))/max(len(target),1))**2
