"""Bounded folio-level association controls; no semantic or language inference."""
import numpy as np

MATRICES=(((12,12),(12,12)),((24,0),(0,24)),((23,1),(1,23)),((16,16),(0,16)))
NAMES=('crossed','exact_confounded','near_confounded','partial')

def validate(hist,hand,category):
 h=np.asarray(hist);a=np.asarray(hand);b=np.asarray(category)
 if h.ndim!=2 or not 1<=len(h)<=512 or not 1<=h.shape[1]<=512 or h.dtype.kind not in 'iu' or np.any(h>10000) or np.any(h<0) or np.any(h.sum(axis=1)==0) or a.shape!=(len(h),) or b.shape!=(len(h),) or a.dtype.kind not in 'iu' or b.dtype.kind not in 'iu' or not set(a.tolist())<={0,1} or not set(b.tolist())<={0,1}:raise ValueError('Bounded positive integer folio histograms and binary covariates required')
 return h,a,b

def joint_information(table):
 z=np.asarray(table,dtype=float)
 if z.ndim!=2 or z.shape[0]!=2 or not 1<=z.shape[1]<=512 or not np.isfinite(z).all() or np.any(z<0) or np.any(z>5120000):raise ValueError('Finite bounded nonnegative two-category table required')
 N=float(z.sum())
 if N==0:return 0.
 row=z.sum(axis=1,keepdims=True);col=z.sum(axis=0,keepdims=True);mask=z>0;denominator=row*col;terms=np.zeros_like(z);terms[mask]=(z[mask]/N)*np.log2(z[mask]*N/denominator[mask]);return max(0.,float(terms.sum()))

def association(hist,hand,category):
 hist,hand,category=validate(hist,hand,category);marginal=joint_information(np.stack([hist[category==s].sum(axis=0) for s in (0,1)]));total=float(hist.sum());conditional=0.
 for h in (0,1):
  selected=hand==h;mass=float(hist[selected].sum())
  if mass:conditional+=(mass/total)*joint_information(np.stack([hist[selected&(category==s)].sum(axis=0) for s in (0,1)]))
 return marginal,conditional

def support(hand,category,fold):
 hand=np.asarray(hand);category=np.asarray(category);fold=np.asarray(fold)
 if hand.ndim!=1 or category.shape!=hand.shape or fold.shape!=hand.shape or any(z.dtype.kind not in 'iu' for z in (hand,category,fold)) or not set(hand.tolist())<={0,1} or not set(category.tolist())<={0,1} or not set(fold.tolist())<={0,1,2}:raise ValueError('Complete binary covariates and three-fold IDs required')
 rows=[]
 for h in (0,1):
  cells=[dict(category=s,groups=int(np.sum((hand==h)&(category==s))),folds=sorted(set(fold[(hand==h)&(category==s)].tolist()))) for s in (0,1)];ready=all(z['groups']>=5 and len(z['folds'])>=3 for z in cells);rows.append(dict(hand=h,cells=cells,ready=ready))
 return rows

def generate(matrix_index,strength_index,replicate):
 if type(matrix_index) is not int or matrix_index not in range(4) or type(strength_index) is not int or strength_index not in (0,1) or type(replicate) is not int or not 0<=replicate<20:raise ValueError('Frozen synthetic grid indices required')
 seed=178001+10000*matrix_index+1000*strength_index+replicate;rng=np.random.default_rng(seed);hands=[];categories=[];tokens=[];probabilities=[];strength=(0.,.25)[strength_index]
 for h in (0,1):
  for s in (0,1):
   ph=np.full(64,.1/32);ph[32*h:32*(h+1)]=.9/32;ps=np.full(64,.1/32);ps[np.arange(64)%2==s]=.9/32;p=(1-strength)*ph+strength*ps
   for i in range(MATRICES[matrix_index][h][s]):hands.append(h);categories.append(s);tokens.append(rng.choice(64,size=200,p=p).astype(np.uint8));probabilities.append(p)
 tokens=np.stack(tokens);hist=np.stack([np.bincount(row,minlength=64) for row in tokens]).astype(np.uint16);return dict(tokens=tokens,hist=hist,hand=np.asarray(hands,dtype=np.uint8),category=np.asarray(categories,dtype=np.uint8),fold=np.arange(len(hands),dtype=np.uint8)%3,probabilities=np.stack(probabilities),seed=seed)
