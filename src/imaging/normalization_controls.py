"""Synthetic counterexamples for information loss in tight-box normalization."""
import numpy as np
from PIL import Image,ImageDraw
UNKNOWN=('horizontal-bar','wide-vertical-bar','solid-square','diagonal','plus')

def unknown_control(label):
 im=Image.new('L',(64,64),210);d=ImageDraw.Draw(im)
 if label=='horizontal-bar':d.rectangle([14,29,48,33],fill=70)
 elif label=='wide-vertical-bar':d.rectangle([24,14,38,48],fill=70)
 elif label=='solid-square':d.rectangle([21,21,41,41],fill=70)
 elif label=='diagonal':d.line([(16,16),(46,46)],fill=70,width=5)
 elif label=='plus':
  d.line([(16,31),(46,31)],fill=70,width=5);d.line([(31,16),(31,46)],fill=70,width=5)
 else:raise ValueError('unknown constructed control')
 return im

def normalize_support(mask,preserve_aspect=True):
 f=np.asarray(mask)
 if f.ndim!=2 or f.dtype!=np.bool_:raise ValueError('2D boolean support required')
 canvas=np.zeros((64,64),dtype=np.float64)
 if not f.any():return canvas
 ys,xs=np.nonzero(f);tight=f[min(ys):max(ys)+1,min(xs):max(xs)+1];h,w=tight.shape
 if preserve_aspect:
  scale=48/max(h,w);nw=max(1,round(w*scale));nh=max(1,round(h*scale))
 else:nw=nh=48
 resized=np.asarray(Image.fromarray(tight.astype(np.uint8)*255).resize((nw,nh),Image.Resampling.NEAREST))>0;x0=(64-nw)//2;y0=(64-nh)//2;canvas[y0:y0+nh,x0:x0+nw]=resized;return canvas