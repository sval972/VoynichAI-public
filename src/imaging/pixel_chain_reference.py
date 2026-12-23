"""Source-free direct pixel convolution and CTC chain reference."""
import numpy as np
from src.imaging.recurrent_numerical_audit import graph_loss_gradient

def fixture():
 rng=np.random.default_rng(189003);X=rng.uniform(0,1,(1,1,4,6));P=dict(kernel=rng.normal(0,.05,(2,1,3,3)),conv_bias=rng.normal(0,.05,2),linear=rng.normal(0,.05,(8,32)),linear_bias=rng.normal(0,.05,32));return X,P

def convolution(X,P):
 pad=np.pad(X,((0,0),(0,0),(1,1),(1,1)));out=np.zeros((1,2,4,3))
 for c in range(2):
  for y in range(4):
   for t in range(3):out[0,c,y,t]=P['conv_bias'][c]+sum(float(pad[0,0,y+j,2*t+k])*float(P['kernel'][c,0,j,k]) for j in range(3) for k in range(3))
 return out

def reference(X,P,target=(2,2)):
 C=convolution(X,P);H=np.tanh(C);E=H[0].transpose(2,0,1).reshape(3,8);Z=E@P['linear']+P['linear_bias'];loss,g=graph_loss_gradient(Z,list(target));factor=1/len(target) if target else 4/len(Z);g=g*factor;G=dict(linear=E.T@g,linear_bias=g.sum(axis=0));gh=(g@P['linear'].T).reshape(3,2,4).transpose(1,2,0)[None];gc=gh*(1-H**2);pad=np.pad(X,((0,0),(0,0),(1,1),(1,1)));gp=np.zeros_like(pad);gw=np.zeros_like(P['kernel']);gb=np.zeros(2)
 for c in range(2):
  for y in range(4):
   for t in range(3):
    v=gc[0,c,y,t];gb[c]+=v
    for j in range(3):
     for k in range(3):gw[c,0,j,k]+=v*pad[0,0,y+j,2*t+k];gp[0,0,y+j,2*t+k]+=v*P['kernel'][c,0,j,k]
 G.update(kernel=gw,conv_bias=gb);return dict(loss=loss*factor,logits=Z,conv=C,input_gradient=gp[:,:,1:-1,1:-1],gradients=G)
