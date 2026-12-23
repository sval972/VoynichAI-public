"""Deterministic equal-source sampling and matched-length synthetic empty examples."""
import numpy as np
FAMILIES=('constant','horizontal_ramp','vertical_ramp','Gaussian_noise')
class BalancedCycles:
 def __init__(self,groups,draws=8,seed=161003):
  if not groups or not 1<=draws<=64 or any(len(v)<draws or len(set(v))!=len(v) for v in groups.values()):raise ValueError('unique groups with enough rows required')
  self.groups={k:list(v) for k,v in sorted(groups.items())};self.draws=draws;self.seed=seed;self.cycles={k:0 for k in self.groups};self.queues={k:[] for k in self.groups};self.round=0
 def next(self):
  self.round+=1;out=[]
  for g,(name,values) in enumerate(self.groups.items()):
   for _ in range(self.draws):
    if not self.queues[name]:
     perm=np.random.default_rng(self.seed+10000*g+self.cycles[name]).permutation(len(values));self.queues[name]=[values[int(i)] for i in perm];self.cycles[name]+=1
    out.append((name,self.queues[name].pop(0)))
  order=np.random.default_rng(self.seed+1000000+self.round).permutation(len(out));return [out[int(i)] for i in order]

def empty_recipe(step,T):
 if not isinstance(step,int) or step<0 or not isinstance(T,int) or not 1<=T<=512:raise ValueError('bounded step/length required')
 if step%2==0:return dict(T=T,family='white',amplitude=0,seed=None)
 k=(step//2)%12;return dict(T=T,family=FAMILIES[k//3],amplitude=(8,24,64)[k%3],seed=161000+step)

def empty_raster(recipe):
 T=recipe['T'];family=recipe['family'];A=recipe['amplitude'];seed=recipe['seed']
 if not isinstance(T,int) or not 1<=T<=512 or family not in ('white',)+FAMILIES or A not in (0,8,24,64) or (family=='white')!=(A==0):raise ValueError('outside empty raster contract')
 shape=(32,2*T)
 if family=='white':v=np.full(shape,255.,dtype=float)
 elif family=='constant':v=np.full(shape,255-A,dtype=float)
 elif family=='horizontal_ramp':v=np.tile(np.linspace(255-2*A,255,2*T),(32,1))
 elif family=='vertical_ramp':v=np.tile(np.linspace(255-2*A,255,32)[:,None],(1,2*T))
 else:
  if not isinstance(seed,int) or seed<0:raise ValueError('noise seed required')
  v=np.random.default_rng(seed).normal(255-A,A,shape)
 return np.clip(np.rint(v),0,255).astype(np.uint8)
