"""Fixed source-free E190 four-arm and data contract."""
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from tools.E186_synthetic_helpers import dataset as original_dataset,order
from src.imaging.synthetic_symbol_lines import synthetic_targets,render_symbols
from src.imaging.line_ctc_control import features
from src.imaging.local_pixel_reader import LocalReader,pixels,optimizer
ARMS={'coarse_wide':('coarse','wide'),'coarse_mixed':('coarse','mixed'),'pixel_wide':('pixel','wide'),'pixel_mixed':('pixel','mixed')}

def dataset():
 rows=[{**z,'source_origin':'sealed_E186_generated_contract'} for z in original_dataset()];fit,_=synthetic_targets()
 for i,target in enumerate(fit):
  raster,X,frames=render_symbols(target,'variable');rows.append(dict(id=f'FIT_variable_{i:03d}',role='FIT_variable',target=list(target),raster=raster,X=X,frames=frames,source_origin='new_variable_FIT_geometry'))
 widths={len(z['X']) for z in rows};old={len(z['X']) for z in rows if z['role']=='EMPTY_white'}
 for T in sorted(widths-old):
  for kind in ('white','noise8'):
   raster=np.full((32,2*T),255,dtype=np.uint8) if kind=='white' else np.clip(255-np.random.default_rng(186100+T).normal(0,8,(32,2*T)),0,255).astype(np.uint8);X,_=features(raster,np.ones_like(raster,dtype=bool));rows.append(dict(id=f'EMPTY_{kind}_{T:03d}',role='EMPTY_'+kind,target=[],raster=raster,X=X,frames=[],source_origin='new_matched_width_empty'))
 return rows

def input_tensor(kind,row,device='cuda'):
 a=pixels(row['raster']) if kind=='pixel' else row['X'];return torch.tensor(a,dtype=torch.float32,device=device)
def models():return {arm:LocalReader(kind).to('cuda',dtype=torch.float32) for arm,(kind,_) in ARMS.items()}
def checkpoint_arrays(models,optimizers):
 out={}
 for arm,model in models.items():
  for name,p in model.named_parameters():
   key=arm+'_'+name.replace('.','_');state=optimizers[arm].state.get(p,{});out[key+'_P']=p.detach().cpu().numpy().copy();out[key+'_m']=state['exp_avg'].detach().cpu().numpy().copy() if state else np.zeros_like(out[key+'_P']);out[key+'_v']=state['exp_avg_sq'].detach().cpu().numpy().copy() if state else np.zeros_like(out[key+'_P']);out[key+'_steps']=np.array(int(state['step']) if state else 0,dtype=np.int64)
 return out
