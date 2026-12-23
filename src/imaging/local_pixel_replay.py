"""Independent functional GPU graph/replay; shared qualified Torch primitives."""
import math
import torch
import torch.nn.functional as F

def functional(kind,X,P):
 if kind=='coarse':return F.linear(torch.tanh(F.linear(X,P['input.weight'],None)),P['head.weight'],P['head.bias'])
 h=X
 for n,stride in ((1,(1,1)),(2,(2,1)),(3,(2,2))):h=torch.tanh(F.conv2d(h,P[f'conv{n}.weight'],P[f'conv{n}.bias'],stride=stride,padding=(1,1)))
 e=h[0].permute(2,0,1).reshape(h.shape[-1],128);return F.linear(e,P['head.weight'],P['head.bias'])

def replay_update(kind,X,P,opt,target):
 opt.zero_grad(set_to_none=True);a=functional(kind,X,P);T=len(a);assert T>=len(target)+sum(a==b for a,b in zip(target,target[1:]));cpu=a.to('cpu',dtype=torch.float64);value=F.ctc_loss(cpu.log_softmax(1).reshape(T,1,32),torch.tensor(target,dtype=torch.int64),torch.tensor([T]),torch.tensor([len(target)]),blank=0,reduction='sum',zero_infinity=False)*(1/len(target) if target else 4/T);value.backward();norm=float(torch.sqrt(sum(torch.sum(p.grad.double()*p.grad.double()) for p in P.values())).detach().cpu());assert math.isfinite(norm)
 if norm>5:
  for p in P.values():p.grad.mul_(5/norm)
 opt.step();return float(value.detach()),norm
