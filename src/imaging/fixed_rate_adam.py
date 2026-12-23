"""Fixed-rate Adam for registered synthetic learnability controls."""
import math
import numpy as np
class FixedRateAdam:
 def __init__(self,parameters,rate):
  if rate not in (.01,.001):raise ValueError('Only registered .01/.001 rates')
  self.rate=float(rate);self.m={k:np.zeros_like(v) for k,v in parameters.items()};self.v={k:np.zeros_like(v) for k,v in parameters.items()};self.steps=0
 def update(self,parameters,gradients):
  if set(parameters)!=set(gradients) or set(parameters)!=set(self.m):raise ValueError('Matching keys required')
  grads={k:np.asarray(g,dtype=np.float64).copy() for k,g in gradients.items()}
  if any(g.shape!=parameters[k].shape or not np.isfinite(g).all() for k,g in grads.items()):raise ValueError('Finite matching gradients required')
  norm=math.sqrt(sum(float(np.sum(g*g)) for g in grads.values()))
  if norm>5:grads={k:g*(5/norm) for k,g in grads.items()}
  self.steps+=1
  for k,g in grads.items():self.m[k]=.9*self.m[k]+.1*g;self.v[k]=.999*self.v[k]+.001*g*g;parameters[k]-=self.rate*(self.m[k]/(1-.9**self.steps))/(np.sqrt(self.v[k]/(1-.999**self.steps))+1e-8)
  return norm
