"""Fixed small line-emission control; exact editorial targets, no glyph labels."""
import numpy as np
from PIL import Image
from src.imaging.ctc_numpy import loss_gradient,greedy_decode,edit_distance
ALPHABET=[None,32]+list(range(0x05d0,0x05eb))+[0xfb4f]

def features(gray,mask,height=32,width_cap=1024):
 gray=np.asarray(gray)
 mask=np.asarray(mask,dtype=bool)
 if gray.ndim!=2 or gray.shape!=mask.shape or not gray.size or gray.dtype!=np.uint8:raise ValueError('matching nonempty uint8 gray/mask required')
 h,w=gray.shape;width=max(1,round(w*height/h))
 if height!=32 or width>width_cap:raise ValueError('frozen view size readiness limit')
 a=gray.copy();a[~mask]=255;view=Image.fromarray(a).resize((width,height),Image.Resampling.BILINEAR).transpose(Image.Transpose.FLIP_LEFT_RIGHT);ink=1-np.asarray(view,dtype=np.float64)/255
 if width%2:ink=np.pad(ink,((0,0),(0,1)),constant_values=0)
 T=ink.shape[1]//2;base=ink.reshape(8,4,T,2).mean(axis=(1,3)).T;padded=np.pad(base,((2,2),(0,0)),constant_values=0);X=np.column_stack([padded[k:k+T] for k in range(5)]+[np.ones(T)]);assert X.shape==(T,41)
 return X,np.asarray(view,dtype=np.uint8)

def encode(codepoints):
 mapping={n:i for i,n in enumerate(ALPHABET) if n is not None}
 try:return [mapping[n] for n in codepoints]
 except KeyError as e:raise ValueError('outside frozen alphabet') from e

def decode(labels):
 if any(k==0 or not 0<=k<len(ALPHABET) for k in labels):raise ValueError('invalid output label')
 return [ALPHABET[k] for k in labels]

def weight_loss_gradient(X,W,target):
 X=np.asarray(X,dtype=np.float64);W=np.asarray(W,dtype=np.float64)
 if X.ndim!=2 or W.ndim!=2 or X.shape[1]!=W.shape[0] or not target:raise ValueError('invalid emission dimensions or empty target')
 loss,g=loss_gradient(X@W,target);length=len(target);return loss/length,X.T@g/length

class Adam:
 def __init__(self,shape):self.m=np.zeros(shape);self.v=np.zeros(shape);self.steps=0
 def update(self,W,g):
  g=np.asarray(g,dtype=np.float64);norm=float(np.linalg.norm(g))
  if not np.all(np.isfinite(g)):raise ValueError('nonfinite gradient')
  if norm>5:g=g*(5/norm)
  self.steps+=1;self.m=.9*self.m+.1*g;self.v=.999*self.v+.001*g*g;mh=self.m/(1-.9**self.steps);vh=self.v/(1-.999**self.steps);W-=.03*mh/(np.sqrt(vh)+1e-8)
  return norm

def score_rows(rows,W,blank_image=False):
 outputs=[]
 for row in rows:
  X=row['features'].copy()
  if blank_image:X[:,:-1]=0
  target=row['target_labels'];pred=greedy_decode(X@W);loss,_=loss_gradient(X@W,target);outputs.append(dict(index=row['index'],role=row['role'],target_codepoints=decode(target),predicted_codepoints=decode(pred),edit_errors=edit_distance(target,pred),target_length=len(target),predicted_length=len(pred),CTC_loss=loss,blank_image=blank_image))
 total=sum(z['target_length'] for z in outputs);errors=sum(z['edit_errors'] for z in outputs)
 return outputs,dict(lines=len(outputs),target_codepoints=total,edit_errors=errors,CER=errors/total if total else None,exact_lines=sum(z['edit_errors']==0 for z in outputs),CTC_loss_per_target=sum(z['CTC_loss'] for z in outputs)/total if total else None)
