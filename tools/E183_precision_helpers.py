"""Frozen E177 input reconstruction for precision diagnostics, no fitting."""
from pathlib import Path
import numpy as np
from tools.run_positional_inventory import load
from src.imaging.line_ctc_control import features
from src.imaging.finer_bands import finer_features
from src.imaging.background_controls import background,FAMILIES
ARMS=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');KEYS=('Wf','Uf','Wb','Ub','Wo');CODEPOINTS=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f,39,58]
def frozen_inputs():
 O=Path('results/E177/v1');M=load(O/'training_manifest.json');F=np.load(O/'features.npz');out=[]
 for m in M:out.append(dict(index=m['key'],role=m['source'],X={kind:F[m['feature_keys'][kind]].copy() for kind in ('coarse','fine')}))
 for T in (40,80,160,320):
  for family in FAMILIES:
   for A in (0,8,24,64):
    gray=background(T,family,A);mask=np.ones_like(gray,dtype=bool);out.append(dict(index=f'background:{T}:{family}:{A}',role='reused_letter_free_background',X={'coarse':features(gray,mask)[0],'fine':finer_features(gray,mask)[0]}))
 for seedbase,prefix,role in ((172000,'reused_E172_Gaussian','reused_E172_Gaussian_background'),(177000,'prospective_E177_Gaussian','prospective_Gaussian_background')):
  for T in (40,80,160,320):
   for A in (0,8,24,64):
    gray=np.clip(np.rint(np.random.default_rng(seedbase+10000*T+A).normal(255-A,A,(32,2*T))),0,255).astype(np.uint8);mask=np.ones_like(gray,dtype=bool);out.append(dict(index=f'{prefix}:{T}:{A}',role=role,X={'coarse':features(gray,mask)[0],'fine':finer_features(gray,mask)[0]}))
 assert len(out)==272;model=load(O/'final_model_freeze.json');weights=np.load(model['model_path']);P={a:{k:weights[a+'_'+k].copy() for k in KEYS} for a in ARMS};return out,P

def greedy_labels(logits):
 result=[];last=None
 for k in np.argmax(logits,axis=1):
  k=int(k)
  if k and k!=last:result.append(k)
  last=k
 return result
