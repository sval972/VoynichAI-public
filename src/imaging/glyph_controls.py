"""Known-answer abstract-shape controls; no manuscript character semantics."""
import hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from .line_support import otsu_foreground
CLASSES=('ring','hook','stem','double-hook')
TRANSLATIONS=((0,0),(-4,0),(4,0),(0,-4),(0,4))
OFFSETS=(-30,0,30)
TEXTURES=(0,12)
STROKES=('identity','dilate','erode')
REPS=('raw','contrast','centered-binary')

def template_mask(label):
 im=Image.new('L',(64,64),0);d=ImageDraw.Draw(im)
 if label=='ring':d.ellipse([18,18,44,44],outline=255,width=5)
 elif label=='hook':d.arc([18,14,44,46],90,330,fill=255,width=5)
 elif label=='stem':d.line([31,14,31,48],fill=255,width=5)
 elif label=='double-hook':
  d.arc([12,18,32,44],90,330,fill=255,width=5);d.arc([32,18,52,44],90,330,fill=255,width=5)
 else:raise ValueError('unknown artificial shape')
 return np.asarray(im)>0

def shift_mask(mask,dx,dy):
 m=np.asarray(mask)
 if m.dtype!=np.bool_ or m.ndim!=2 or abs(dx)>=m.shape[1] or abs(dy)>=m.shape[0]:raise ValueError('bounded shift of boolean mask required')
 out=np.zeros_like(m);h,w=m.shape;x0=max(0,dx);x1=min(w,w+dx);y0=max(0,dy);y1=min(h,h+dy);out[y0:y1,x0:x1]=m[y0-dy:y1-dy,x0-dx:x1-dx];return out

def render_control(label,dx=0,dy=0,offset=0,texture=0,stroke='identity'):
 if offset not in OFFSETS or texture not in TEXTURES or stroke not in STROKES:raise ValueError('registered parameters only')
 mask=np.zeros((64,64),dtype=bool) if label=='blank' else template_mask(label)
 if stroke!='identity':
  im=Image.fromarray(mask.astype(np.uint8)*255);mask=np.asarray(im.filter(ImageFilter.MaxFilter(3) if stroke=='dilate' else ImageFilter.MinFilter(3)))>0
 mask=shift_mask(mask,dx,dy)
 key=f'E136-v1|{label}|{dx}|{dy}|{offset}|{texture}|{stroke}';seed=int.from_bytes(hashlib.sha256(key.encode()).digest()[:8],'big')
 rng=np.random.default_rng(seed);noise=rng.integers(-texture,texture+1,size=(64,64),dtype=np.int16) if texture else np.zeros((64,64),dtype=np.int16)
 gray=np.clip(210+offset+noise,0,255).astype(np.uint8);gray[mask]=np.uint8(70+offset)
 return Image.fromarray(gray),dict(seed=seed,mask_pixels=int(mask.sum()),key=key)

def features(image):
 gray=np.asarray(image.convert('L'),dtype=np.float64);f,t,deg=otsu_foreground(image);canvas=np.zeros((64,64),dtype=np.float64)
 if f.any():
  ys,xs=np.nonzero(f);tight=f[ys.min():ys.max()+1,xs.min():xs.max()+1];resized=np.asarray(Image.fromarray(tight.astype(np.uint8)*255).resize((48,48),Image.Resampling.NEAREST))>0;canvas[8:56,8:56]=resized
 return dict(raw=gray/255.,contrast=np.clip((np.median(gray)-gray)/140.,0,1),**{'centered-binary':canvas}),dict(threshold=t,degenerate=deg,foreground_pixels=int(f.sum()),rejected=bool(deg or f.sum()<30))

def decision(distances,rejected):
 d=[float(x) for x in distances];minimum=min(d);ties=[i for i,x in enumerate(d) if x==minimum]
 return dict(choice=None if rejected or len(ties)!=1 else CLASSES[ties[0]],tie=len(ties)>1,nearest_classes=[CLASSES[i] for i in ties])

def score(image,templates):
 feat,gate=features(image);results={}
 for rep in REPS:
  distances=[float(np.mean((feat[rep]-templates[label][rep])**2)) for label in CLASSES]
  results[rep]=dict(distances=distances,**decision(distances,gate['rejected']))
 return dict(gate=gate,representations=results)