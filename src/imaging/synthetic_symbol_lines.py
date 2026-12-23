"""Opaque known-answer strip symbols, not historical glyphs or language labels."""
import itertools
import numpy as np
from src.imaging.line_ctc_control import features
LABELS=(2,3,4,5)
def render_symbols(target,mode='wide'):
 target=list(target)
 if mode not in ('wide','variable') or len(target)>8 or any(type(k) is not int or k not in LABELS for k in target):raise ValueError('Bounded opaque labels and fixed geometry required')
 frames=[0]
 for i,k in enumerate(target):
  frames.extend([k]*(3 if mode=='wide' else 1+(k+i)%4))
  if mode=='wide' or i+1<len(target) and target[i+1]==k:frames.append(0)
 frames.append(0);reading=np.full((32,2*len(frames)),255,dtype=np.uint8)
 for t,k in enumerate(frames):
  if k:reading[8*(k-2):8*(k-1),2*t:2*t+2]=95
 raster=reading[:,::-1].copy();X,view=features(raster,np.ones_like(raster,dtype=bool));assert np.array_equal(view,reading);return raster,X,frames

def synthetic_targets():
 fit=[(k,) for k in LABELS]+list(itertools.product(LABELS,repeat=2))+[(2,3,4,5),(3,4,5,2),(4,5,2,3),(5,2,3,4)];probe=list(itertools.product(LABELS,repeat=3));return fit,probe
