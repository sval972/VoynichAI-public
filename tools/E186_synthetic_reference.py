"""Independent formula replay and raster/feature construction for E186."""
import math
import numpy as np
from src.imaging.ctc_numpy import loss_gradient
from src.imaging.recurrent_replay_audit import replay_objective

def scalar_features(raster):
 a=raster[:,::-1];T=a.shape[1]//2;b=np.zeros((T,8))
 for t in range(T):
  for j in range(8):b[t,j]=sum(1-float(a[y,x])/255 for y in range(4*j,4*j+4) for x in range(2*t,2*t+2))/8
 X=np.zeros((T,41));X[:,-1]=1
 for t in range(T):
  for q,d in enumerate((-2,-1,0,1,2)):
   if 0<=t+d<T:X[t,q*8:(q+1)*8]=b[t+d]
 return X

def replay(arch,X,P,target):
 if arch=='recurrent':return replay_objective(X,P,target)
 h=np.tanh(X@P['W1']);e=np.concatenate((h,np.ones((len(X),1))),axis=1);z=e@P['W2'];loss,g=loss_gradient(z,target);n=len(target) if target else len(X);g=g/n;G2=e.T@g;G1=X.T@((g@P['W2'][:-1].T)*(1-h*h));factor=1 if target else 4;return factor*(loss/n),dict(W1=factor*G1,W2=factor*G2),z

class ReplayAdam:
 def __init__(self,P,rate):self.rate=rate;self.m={k:np.zeros_like(x) for k,x in P.items()};self.v={k:np.zeros_like(x) for k,x in P.items()};self.steps=0
 def update(self,P,G):
  norm=math.sqrt(sum(float(np.sum(g*g)) for g in G.values()));G={k:g*(5/norm) for k,g in G.items()} if norm>5 else G;self.steps+=1
  for k,g in G.items():self.m[k]=.9*self.m[k]+.1*g;self.v[k]=.999*self.v[k]+.001*g*g;P[k]-=self.rate*(self.m[k]/(1-.9**self.steps))/(np.sqrt(self.v[k]/(1-.999**self.steps))+1e-8)
  return norm
