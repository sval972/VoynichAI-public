"""Direct full-chain NumPy convolution/derivative reference with horizontal dilation."""
import numpy as np
from src.imaging.recurrent_numerical_audit import graph_loss_gradient

def conv(X,W,b,stride,dilation):
 sy,sx=stride;dx=dilation;N,C,H,L=X.shape;O=W.shape[0];OH=(H-1)//sy+1;OL=(L-1)//sx+1;pad=np.pad(X,((0,0),(0,0),(1,1),(dx,dx)));out=np.broadcast_to(b[None,:,None,None],(N,O,OH,OL)).copy()
 for ky in range(3):
  for kx in range(3):
   window=pad[:,:,ky:ky+OH*sy:sy,kx*dx:kx*dx+OL*sx:sx];out+=np.einsum('oc,nchw->nohw',W[:,:,ky,kx],window,optimize=False)
 return out,pad

def conv_backward(G,X,W,pad,stride,dilation):
 sy,sx=stride;dx=dilation;OH,OL=G.shape[2:];gradX=np.zeros_like(pad);gradW=np.zeros_like(W)
 for ky in range(3):
  for kx in range(3):
   ys=slice(ky,ky+OH*sy,sy);xs=slice(kx*dx,kx*dx+OL*sx,sx);window=pad[:,:,ys,xs];gradW[:,:,ky,kx]=np.einsum('nohw,nchw->oc',G,window,optimize=False);gradX[:,:,ys,xs]+=np.einsum('oc,nohw->nchw',W[:,:,ky,kx],G,optimize=False)
 return np.ascontiguousarray(gradX[:,:,1:1+X.shape[2],dx:dx+X.shape[3]]),gradW,G.sum(axis=(0,2,3))

def chain_reference(context,X,P,target):
 schedule=(1,1,1) if context=='near' else (1,2,4) if context=='wide' else None
 if schedule is None:raise ValueError('Frozen schedule required')
 h=X.astype(float);cache=[]
 for n,(s,d) in enumerate(zip(((1,1),(2,1),(2,2)),schedule),1):
  C,pad=conv(h,P[f'conv{n}.weight'],P[f'conv{n}.bias'],s,d);out=np.tanh(C);cache.append((h,pad,out,s,d));h=out
 T=h.shape[-1];E=h[0].transpose(2,0,1).reshape(T,128);Z=E@P['head.weight'].T+P['head.bias'];loss,g=graph_loss_gradient(Z,list(target));factor=1/len(target) if target else 4/T;g*=factor;grads={'head.weight':g.T@E,'head.bias':g.sum(axis=0)};gh=(g@P['head.weight']).reshape(T,16,8).transpose(1,2,0)[None]
 for n in (3,2,1):
  old,pad,out,stride,d=cache[n-1];gc=gh*(1-out*out);gh,gw,gb=conv_backward(gc,old,P[f'conv{n}.weight'],pad,stride,d);grads[f'conv{n}.weight']=gw;grads[f'conv{n}.bias']=gb
 return dict(logits=Z,loss=loss*factor,input_gradient=gh,gradients=grads)
