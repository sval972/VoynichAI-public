"""Frozen source-free E186 geometry/training contract; opaque labels only."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from src.imaging.synthetic_symbol_lines import synthetic_targets,render_symbols
from src.imaging.line_ctc_control import features
from src.imaging.bidirectional_ctc32 import initialize_bidirectional32,objective_bidirectional32,forward_bidirectional32
from src.imaging.export_ctc32 import initialize32,objective32,forward32
from src.imaging.fixed_rate_adam import FixedRateAdam
ARMS={'recurrent_010':('recurrent',.01),'recurrent_001':('recurrent',.001),'local_010':('local',.01),'local_001':('local',.001)}
ROUNDS=300

def dataset():
 fit,probe=synthetic_targets();rows=[]
 for role,targets,mode in [('FIT',fit,'wide'),('PROBE_wide',probe,'wide'),('PROBE_variable',probe,'variable')]:
  for i,target in enumerate(targets):
   raster,X,frames=render_symbols(target,mode);rows.append(dict(id=f'{role}_{i:03d}',role=role,target=list(target),raster=raster,X=X,frames=frames))
 widths=sorted({len(r['X']) for r in rows})
 for T in widths:
  for kind in ('white','noise8'):
   rng=np.random.default_rng(186100+T);raster=np.full((32,2*T),255,dtype=np.uint8) if kind=='white' else np.clip(255-rng.normal(0,8,(32,2*T)),0,255).astype(np.uint8);X,_=features(raster,np.ones_like(raster,dtype=bool));rows.append(dict(id=f'EMPTY_{kind}_{T:03d}',role='EMPTY_'+kind,target=[],raster=raster,X=X,frames=[]))
 return rows

def order(round_number):return np.random.default_rng(186003+round_number).permutation(24).tolist()

def initialize(architecture):return initialize_bidirectional32(41,24,177003) if architecture=='recurrent' else initialize32(41,64,177003)
def objective(architecture,X,P,target):return objective_bidirectional32(X,P,target,4) if architecture=='recurrent' else objective32(X,P,target,4)
def logits(architecture,X,P):return forward_bidirectional32(X,P)[0] if architecture=='recurrent' else forward32(X,P)[0]
def arrays(parameters,optimizers):
 out={}
 for arm,P in parameters.items():
  A=optimizers[arm]
  for k,v in P.items():out[arm+'_P_'+k]=v;out[arm+'_m_'+k]=A.m[k];out[arm+'_v_'+k]=A.v[k]
  out[arm+'_steps']=np.array(A.steps,dtype=np.int64)
 return out
