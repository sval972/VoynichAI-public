"""E191 existing FIT sources, declared views and canonical tensor layout."""
from pathlib import Path
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from PIL import Image
from tools.run_positional_inventory import load
from src.imaging.pixel_fit_geometry import prepare_reading,three_views,pixel_input,reading_features
from src.imaging.export_ctc32 import encode32
from src.imaging.local_pixel_reader import LocalReader,optimizer
from src.imaging.background_controls import background,FAMILIES
ARMS={'paired_coarse':'coarse','mispaired_coarse':'coarse','paired_pixel':'pixel','mispaired_pixel':'pixel'}

def historical_rows():
 old=load('results/E172/v1/training_manifest.json');pre=load('results/E172/v1/preflight.json');bykey={z['key']:z for z in old};donors=pre['cyclic_donors'];rows={};meta=[]
 for source in load('results/E160/v1/acquired_sources.json'):
  group=source['source_id'];assert source['role']=='FIT';contracts={z['index']:z for z in load(f'results/E160/v1/{group}/line_contract.json')}
  with Image.open(source['JPEG']['path']) as image:
   for z in old:
    if z['source']!=group:continue
    key=z['key'];c=contracts[z['index']];assert c['source_raster_box']==z['source_box'];target=encode32(z['target_codepoints']);other=encode32(bykey[donors[key]]['target_codepoints']);minimum=max(len(t)+sum(a==b for a,b in zip(t,t[1:])) for t in (target,other));gray=np.array(image.crop(c['source_raster_box']).convert('L'));mask=np.array(Image.open(c['mask_path']))==255;reading,X=prepare_reading(gray,mask);assert len(X)==z['T'];views=three_views(reading,minimum);record={**z,'target_labels':target,'donor_key':donors[key],'minimum_frames_both':minimum,'view_frames':{k:len(v['X']) for k,v in views.items()},'canonical_numpy_C_layout':True};rows[key]=dict(**record,views=views);meta.append(record)
 assert len(rows)==176 and list(rows)==[z['key'] for z in old];return rows,meta,pre['groups'],donors

def tensor_inputs(kind,view,device='cuda'):
 a=pixel_input(view['reading']) if kind=='pixel' else np.ascontiguousarray(view['X']);t=torch.tensor(a,dtype=torch.float32,device=device);assert t.is_contiguous();return t

def models():return {a:LocalReader(kind,seed=191003).cuda() for a,kind in ARMS.items()}

def background_rows():
 out=[]
 for T in (40,80,160,320):
  for family in FAMILIES:
   for A in (0,8,24,64):
    a=background(T,family,A);reading,X=prepare_reading(a,np.ones_like(a,bool));out.append(dict(key=f'background_{T}_{family}_{A}',role='reused_letter_free_background',subset='background',target_labels=[],views={'original':dict(reading=reading,X=X)}))
 for z in load('results/E172/v1/prospective_background_manifest.json'):
  T=z['T'];A=z['amplitude'];seed=z['seed'];a=np.clip(np.rint(np.random.default_rng(seed).normal(255-A,A,(32,2*T))),0,255).astype(np.uint8);reading,X=prepare_reading(a,np.ones_like(a,bool));out.append(dict(key=f'prospective_Gaussian_{T}_{A}',role='prospective_Gaussian_background',subset='background',target_labels=[],views={'original':dict(reading=reading,X=X)}))
 assert len(out)==80;return out

def key_array(key,geometry,kind):return key.replace(':','__')+'__'+geometry+'__'+kind
