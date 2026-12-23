"""E196 fixed same-parameter near/wide pixel paths; no change to old readers."""
import torch
import torch.nn.functional as F
from src.imaging.local_pixel_reader import LocalReader
SCHEDULES={'near':(1,1,1),'wide':(1,2,4)}
class ContextPixelReader(LocalReader):
 def __init__(self,context,seed=196003):
  if context not in SCHEDULES:raise ValueError('Frozen near/wide configuration required')
  super().__init__('pixel',seed);self.context=context
  for n,d in enumerate(SCHEDULES[context],1):
   layer=getattr(self,f'conv{n}');layer.dilation=(1,d);layer.padding=(1,d)
 def forward(self,X):
  if X.ndim!=4 or X.shape[:3]!=(1,1,32) or not 2<=X.shape[-1]<=1024 or X.shape[-1]%2:raise ValueError('32-high even-width bounded C-order input required')
  if not X.is_contiguous():raise ValueError('Explicit canonical C input required')
  return super().forward(X)

def functional_context(context,X,P):
 if context not in SCHEDULES:raise ValueError('Frozen configuration required')
 h=X
 for n,(s,d) in enumerate(zip(((1,1),(2,1),(2,2)),SCHEDULES[context]),1):h=torch.tanh(F.conv2d(h,P[f'conv{n}.weight'],P[f'conv{n}.bias'],stride=s,padding=(1,d),dilation=(1,d)))
 e=h[0].permute(2,0,1).reshape(h.shape[-1],128);return F.linear(e,P['head.weight'],P['head.bias'])
