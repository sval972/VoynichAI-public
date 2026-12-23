"""Source-free local pixel/coarse readers, CPU CTC and frozen feasibility policy."""
import math
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
from src.imaging.export_ctc32 import initialize32

class LocalReader(nn.Module):
 def __init__(self,kind,seed=190003):
  super().__init__();self.kind=kind;rng=np.random.default_rng(seed)
  if kind=='pixel':
   self.conv1=nn.Conv2d(1,8,3,padding=1);self.conv2=nn.Conv2d(8,16,3,padding=1,stride=(2,1));self.conv3=nn.Conv2d(16,16,3,padding=1,stride=(2,2));self.head=nn.Linear(128,32)
   with torch.no_grad():
    for conv in (self.conv1,self.conv2,self.conv3):conv.weight.copy_(torch.tensor(rng.normal(0,1/math.sqrt(conv.in_channels*9),tuple(conv.weight.shape)),dtype=conv.weight.dtype));conv.bias.zero_()
    self.head.weight.copy_(torch.tensor(rng.normal(0,1/math.sqrt(128),tuple(self.head.weight.shape)),dtype=self.head.weight.dtype));self.head.bias.zero_()
  elif kind=='coarse':
   self.input=nn.Linear(41,105,bias=False);self.head=nn.Linear(105,32);P=initialize32(41,105,seed)
   with torch.no_grad():self.input.weight.copy_(torch.tensor(P['W1'].T,dtype=self.input.weight.dtype));self.head.weight.copy_(torch.tensor(P['W2'][:-1].T,dtype=self.head.weight.dtype));self.head.bias.copy_(torch.tensor(P['W2'][-1],dtype=self.head.bias.dtype))
  else:raise ValueError('Named pixel/coarse architecture required')
 def forward(self,X):
  if self.kind=='coarse':return self.head(torch.tanh(self.input(X)))
  h=torch.tanh(self.conv1(X));h=torch.tanh(self.conv2(h));h=torch.tanh(self.conv3(h));T=h.shape[-1];e=h[0].permute(2,0,1).reshape(T,128);return self.head(e)

def pixels(raster):
 if raster.dtype!=np.uint8 or raster.ndim!=2 or raster.shape[0]!=32 or not 2<=raster.shape[1]<=1024 or raster.shape[1]%2:raise ValueError('Frozen32-high even-width grayscale source-free raster required')
 return ((1-raster[:,::-1].astype(np.float64)/255)[None,None]).copy()

def feasible(T,target):
 target=list(target)
 if any(type(k) is not int or not 1<=k<32 for k in target) or type(T) is not int or T<1 or T<len(target)+sum(a==b for a,b in zip(target,target[1:])):raise ValueError('Explicit CTC feasibility required; no zero_infinity erasure')
 return target

def ctc_objective(logits,target):
 target=feasible(len(logits),target);cpu=logits.to('cpu',dtype=torch.float64);T=len(cpu);loss=F.ctc_loss(cpu.log_softmax(1).reshape(T,1,32),torch.tensor(target,dtype=torch.int64),torch.tensor([T]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False);factor=1/len(target) if target else 4/T;value=loss*factor
 if not torch.isfinite(value):raise ValueError('Finite feasible objective required')
 return value

def optimizer(parameters):return torch.optim.Adam(parameters,lr=.001,betas=(.9,.999),eps=1e-8,foreach=False,fused=False,amsgrad=False)
def update(model,opt,X,target):
 opt.zero_grad(set_to_none=True);value=ctc_objective(model(X),target);value.backward();norm=float(torch.sqrt(sum(torch.sum(p.grad.double()*p.grad.double()) for p in model.parameters())).detach().cpu())
 if not math.isfinite(norm):raise ValueError('Finite gradient required')
 if norm>5:
  for p in model.parameters():p.grad.mul_(5/norm)
 opt.step();return float(value.detach()),norm
