"""Restore immutable CTC model/Adam state without changing any stored arrays."""
import re
import numpy as np
from src.imaging.nonlinear_ctc import JointAdam

def restore_arm(archive,arm):
 if not isinstance(arm,str) or not re.fullmatch('[A-Za-z_]+',arm):raise ValueError('literal arm identifier required')
 p={k:np.asarray(archive[arm+'_'+k],dtype=float).copy() for k in ('W1','W2')};a,b=p['W1'],p['W2']
 if a.ndim!=2 or b.ndim!=2 or not 2<=a.shape[0]<=256 or not 1<=a.shape[1]<=128 or b.shape[0]!=a.shape[1]+1 or not 1<=b.shape[1]<=30 or any(not np.isfinite(v).all() for v in p.values()):raise ValueError('invalid finite model dimensions')
 step=np.asarray(archive[arm+'_steps'])
 if step.ndim!=0 or not np.issubdtype(step.dtype,np.integer) or int(step)<0:raise ValueError('nonnegative integer scalar step required')
 opt=JointAdam(p);opt.steps=int(step)
 for name in p:
  m=np.asarray(archive[arm+'_m_'+name],dtype=float).copy();v=np.asarray(archive[arm+'_v_'+name],dtype=float).copy()
  if m.shape!=p[name].shape or v.shape!=p[name].shape or not np.isfinite(m).all() or not np.isfinite(v).all() or (v<0).any():raise ValueError('invalid Adam moment state')
  opt.m[name]=m;opt.v[name]=v
 return p,opt
