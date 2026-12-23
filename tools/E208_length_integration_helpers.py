import numpy as np

def cases():
 rows=[]
 for i,T in enumerate((8,12,16,20)):
  if i==0:a=np.full((32,2*T),.1)
  elif i==1:a=np.random.default_rng(208003).uniform(0,1,(32,2*T))
  elif i==2:a=np.zeros((32,2*T));a[:,2::6]=1
  else:a=np.tile(np.linspace(0,1,2*T),(32,1))
  for j,target in enumerate(([],[1,2,1])):rows.append(dict(id=f'generated_{i}_{j}',T=T,target=target,input=a[None,None].tolist()))
 return rows
