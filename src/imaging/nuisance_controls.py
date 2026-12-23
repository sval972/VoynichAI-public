"""Fresh synthetic nuisance recipes with immutable prior visual methods."""
import hashlib
import numpy as np
from PIL import Image,ImageFilter
from .glyph_controls import template_mask
ANGLES=(-10,0,10)
SHEARS=(-.12,0,.12)
BLURS=(0,.8)
CONTRASTS=(40,80,140)
TEXTURES=(0,12)
SLOPES=(0,24)

def nuisance_mask(label,angle,shear,blur):
 if label=='blank':return np.zeros((64,64),dtype=np.float64)
 im=Image.fromarray(template_mask(label).astype(np.uint8)*255)
 im=im.rotate(angle,resample=Image.Resampling.NEAREST,expand=False,fillcolor=0)
 im=im.transform((64,64),Image.Transform.AFFINE,(1,shear,-shear*31.5,0,1,0),resample=Image.Resampling.NEAREST,fillcolor=0)
 if blur:im=im.filter(ImageFilter.GaussianBlur(blur))
 return np.asarray(im,dtype=np.float64)/255

def render_nuisance(label,angle=0,shear=0,blur=0,contrast=140,texture=0,slope=0):
 if angle not in ANGLES or shear not in SHEARS or blur not in BLURS or contrast not in CONTRASTS or texture not in TEXTURES or slope not in (0,24,60):raise ValueError('registered nuisance parameters only')
 alpha=nuisance_mask(label,angle,shear,blur);key=f'E139-v1|{label}|{angle}|{shear}|{blur}|{contrast}|{texture}|{slope}';seed=int.from_bytes(hashlib.sha256(key.encode()).digest()[:8],'big')
 base=np.broadcast_to(210+slope*(np.arange(64,dtype=float)-31.5)/63,(64,64));rng=np.random.default_rng(seed);noise=rng.integers(-texture,texture+1,size=(64,64),dtype=np.int16) if texture else np.zeros((64,64),dtype=np.int16)
 gray=np.clip(np.rint(base+noise*(1-alpha)-contrast*alpha),0,255).astype(np.uint8)
 return Image.fromarray(gray),dict(key=key,seed=seed,source_label=label,alpha_sum=float(alpha.sum()),positive_alpha_pixels=int((alpha>0).sum()),gray_min=int(gray.min()),gray_max=int(gray.max()))