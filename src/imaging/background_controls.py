"""Exactly specified letter-free synthetic background rasters; no source fitting."""
import numpy as np
FAMILIES=('constant','horizontal_ramp','vertical_ramp','Gaussian_noise')

def background(T,family,amplitude):
 if T not in (40,80,160,320) or family not in FAMILIES or amplitude not in (0,8,24,64):raise ValueError('outside frozen background grid')
 A=amplitude;shape=(32,2*T)
 if family=='constant':values=np.full(shape,255-A,dtype=float)
 elif family=='horizontal_ramp':values=np.tile(np.linspace(255-2*A,255,2*T),(32,1))
 elif family=='vertical_ramp':values=np.tile(np.linspace(255-2*A,255,32)[:,None],(1,2*T))
 else:seed=156000+10000*T+100*FAMILIES.index(family)+A;values=np.random.default_rng(seed).normal(255-A,A,shape)
 return np.clip(np.rint(values),0,255).astype(np.uint8)
