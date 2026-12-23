"""Independent NumPy forward/full derivative for fixed local pixel CNN."""
import numpy as np
from src.imaging.recurrent_numerical_audit import graph_loss_gradient

def conv(X,W,b,stride):
 sy,sx=stride;pad=np.pad(X,((0,0),(1,1),(1,1)));C,H,Width=X.shape;OY=(H-1)//sy+1;OX=(Width-1)//sx+1;out=np.zeros((len(b),OY,OX))
 for y in range(OY):
  for x in range(OX):out[:,y,x]=np.einsum('oijk,ijk->o',W,pad[:,y*sy:y*sy+3,x*sx:x*sx+3])+b
 return out

def backward(X,W,G,stride):
 sy,sx=stride;pad=np.pad(X,((0,0),(1,1),(1,1)));gp=np.zeros_like(pad);gw=np.zeros_like(W);gb=G.sum(axis=(1,2))
 for y in range(G.shape[1]):
  for x in range(G.shape[2]):
   patch=pad[:,y*sy:y*sy+3,x*sx:x*sx+3];g=G[:,y,x];gw+=g[:,None,None,None]*patch[None];gp[:,y*sy:y*sy+3,x*sx:x*sx+3]+=np.einsum('o,oijk->ijk',g,W)
 return gp[:,1:-1,1:-1],gw,gb

def pixel_reference(X,P,target):
 states=[X[0]];strides=[(1,1),(2,1),(2,2)]
 for n,s in enumerate(strides,1):states.append(np.tanh(conv(states[-1],P[f'conv{n}.weight'],P[f'conv{n}.bias'],s)))
 T=states[-1].shape[-1];E=states[-1].transpose(2,0,1).reshape(T,128);Z=E@P['head.weight'].T+P['head.bias'];loss,g=graph_loss_gradient(Z,target);factor=1/len(target) if target else 4/T;g=g*factor;G={'head.weight':g.T@E,'head.bias':g.sum(axis=0)};carry=(g@P['head.weight']).reshape(T,16,8).transpose(1,2,0)
 for n in (3,2,1):
  local=carry*(1-states[n]**2);carry,gw,gb=backward(states[n-1],P[f'conv{n}.weight'],local,strides[n-1]);G[f'conv{n}.weight']=gw;G[f'conv{n}.bias']=gb
 return dict(loss=loss*factor,logits=Z,gradients=G,input_gradient=carry[None])
