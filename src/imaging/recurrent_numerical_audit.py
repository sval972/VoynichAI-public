"""Independent full state-graph and scalar recurrent calculations for E176."""
import math,itertools
import numpy as np

def graph_loss_gradient(logits,target):
 a=np.asarray(logits,dtype=float);T,C=a.shape;states=[0]
 for k in target:states.extend([int(k),0])
 if T<len(target)+sum(x==y for x,y in zip(target,target[1:])):raise ValueError('Infeasible target')
 S=len(states);lp=a-a.max(axis=1,keepdims=True);lp-=np.log(np.exp(lp).sum(axis=1,keepdims=True));edges=np.full((S,S),-np.inf)
 for source in range(S):
  for destination in range(S):
   if destination==source or destination==source+1 or (destination==source+2 and states[destination]!=0 and states[destination]!=states[source]):edges[source,destination]=0
 A=np.full((T,S),-np.inf);A[0,0]=lp[0,0]
 if S>1:A[0,1]=lp[0,states[1]]
 for t in range(1,T):A[t]=np.logaddexp.reduce(A[t-1,:,None]+edges,axis=0)+lp[t,states]
 last=[S-1] if S==1 else [S-2,S-1];total=float(np.logaddexp.reduce(A[-1,last]));B=np.full((T,S),-np.inf);B[-1,last]=0
 for t in range(T-2,-1,-1):B[t]=np.logaddexp.reduce(edges+lp[t+1,states][None,:]+B[t+1,None,:],axis=1)
 occupancy=np.exp(A+B-total);posterior=np.zeros_like(a)
 for t in range(T):
  for s,k in enumerate(states):posterior[t,k]+=occupancy[t,s]
 assert np.max(np.abs(posterior.sum(axis=1)-1))<=1e-8
 return -total,np.exp(lp)-posterior

def scalar_forward(X,P):
 T,D=X.shape;H=P['Uf'].shape[0];hf=np.zeros((T,H));hb=np.zeros((T,H))
 for t in range(T):
  for j in range(H):hf[t,j]=math.tanh(sum(float(X[t,d])*float(P['Wf'][d,j]) for d in range(D))+sum(float(hf[t-1,k])*float(P['Uf'][k,j]) for k in range(H)) if t else sum(float(X[t,d])*float(P['Wf'][d,j]) for d in range(D)))
 for t in range(T-1,-1,-1):
  for j in range(H):hb[t,j]=math.tanh(sum(float(X[t,d])*float(P['Wb'][d,j]) for d in range(D))+sum(float(hb[t+1,k])*float(P['Ub'][k,j]) for k in range(H)) if t+1<T else sum(float(X[t,d])*float(P['Wb'][d,j]) for d in range(D)))
 E=np.concatenate((hf,hb,np.ones((T,1))),axis=1);logits=np.empty((T,32))
 for t in range(T):
  for c in range(32):logits[t,c]=sum(float(E[t,j])*float(P['Wo'][j,c]) for j in range(2*H+1))
 return logits,(X,hf,hb,E)

def scalar_backward(g,cache,P):
 X,hf,hb,E=cache;T,D=X.shape;H=hf.shape[1];G={k:np.zeros_like(v) for k,v in P.items()};df=np.zeros_like(hf);db=np.zeros_like(hb);dx=np.zeros_like(X)
 for t in range(T-1,-1,-1):
  for j in range(H):
   direct=sum(float(g[t,c])*float(P['Wo'][j,c]) for c in range(32));future=sum(float(df[t+1,k])*float(P['Uf'][j,k]) for k in range(H)) if t+1<T else 0;df[t,j]=(direct+future)*(1-hf[t,j]**2)
 for t in range(T):
  for j in range(H):
   direct=sum(float(g[t,c])*float(P['Wo'][H+j,c]) for c in range(32));past=sum(float(db[t-1,k])*float(P['Ub'][j,k]) for k in range(H)) if t else 0;db[t,j]=(direct+past)*(1-hb[t,j]**2)
 for d in range(D):
  for j in range(H):G['Wf'][d,j]=sum(float(X[t,d])*float(df[t,j]) for t in range(T));G['Wb'][d,j]=sum(float(X[t,d])*float(db[t,j]) for t in range(T))
 for i in range(H):
  for j in range(H):G['Uf'][i,j]=sum(float(hf[t-1,i])*float(df[t,j]) for t in range(1,T));G['Ub'][i,j]=sum(float(hb[t+1,i])*float(db[t,j]) for t in range(T-1))
 for j in range(2*H+1):
  for c in range(32):G['Wo'][j,c]=sum(float(E[t,j])*float(g[t,c]) for t in range(T))
 for t in range(T):
  for d in range(D):dx[t,d]=sum(float(df[t,j])*float(P['Wf'][d,j])+float(db[t,j])*float(P['Wb'][d,j]) for j in range(H))
 return G,dx

def exhaustive_log_probability(logits,target):
 a=np.asarray(logits);T,C=a.shape;assert T<=3 and C==32;p=np.exp(a-a.max(axis=1,keepdims=True));p/=p.sum(axis=1,keepdims=True);mass=0.
 for path in itertools.product(range(C),repeat=T):
  collapsed=[];last=None;value=1.
  for t,k in enumerate(path):
   value*=float(p[t,k])
   if k!=last and k!=0:collapsed.append(k)
   last=k
  if collapsed==list(target):mass+=value
 return math.log(mass) if mass else -math.inf
