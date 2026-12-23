"""E208 expected-length update; existing model/optimizer remain unchanged."""
import math,torch
from src.imaging.ctc_expected_length import combined_objective

def update_length(model,opt,X,target,weight=.25):
 opt.zero_grad(set_to_none=True);value=combined_objective(model(X),target,weight)
 if not torch.isfinite(value):raise ValueError('Finite feasible objective required')
 value.backward();norm=float(torch.sqrt(sum(torch.sum(p.grad.double()*p.grad.double()) for p in model.parameters())).detach().cpu())
 if not math.isfinite(norm):raise ValueError('Finite gradient required')
 if norm>5:
  for p in model.parameters():p.grad.mul_(5/norm)
 opt.step();return float(value.detach()),norm
