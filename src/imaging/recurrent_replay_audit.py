"""Separate vector replay for fixed training; scalar gradients qualified in E176."""
import numpy as np
from src.imaging.ctc_numpy import loss_gradient

def replay_objective(X,P,target):
 T=len(X);H=P['Uf'].shape[0];f=np.zeros((T,H));b=np.zeros((T,H));state=np.zeros(H);inputs=X@P['Wf']
 for t in range(T):state=np.tanh(inputs[t]+state@P['Uf']);f[t]=state
 state=np.zeros(H);inputs=X@P['Wb']
 for t in range(T-1,-1,-1):state=np.tanh(inputs[t]+state@P['Ub']);b[t]=state
 E=np.concatenate((f,b,np.ones((T,1))),axis=1);logits=E@P['Wo'];loss,g=loss_gradient(logits,target);factor=4/T if not target else 1/len(target);g=g*factor;hidden=g@P['Wo'][:-1].T;df=np.zeros_like(f);db=np.zeros_like(b);carry=np.zeros(H)
 for t in range(T-1,-1,-1):df[t]=(hidden[t,:H]+carry)*(1-f[t]**2);carry=df[t]@P['Uf'].T
 carry=np.zeros(H)
 for t in range(T):db[t]=(hidden[t,H:]+carry)*(1-b[t]**2);carry=db[t]@P['Ub'].T
 G=dict(Wf=X.T@df,Uf=f[:-1].T@df[1:],Wb=X.T@db,Ub=b[1:].T@db[:-1],Wo=E.T@g)
 return loss*factor,G,logits
