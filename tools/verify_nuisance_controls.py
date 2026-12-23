from pathlib import Path
from datetime import datetime,timezone
from itertools import product
import sys,subprocess,hashlib
import numpy as np
from PIL import Image,ImageFilter
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E139/v1');r=load('data/metadata/E139_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_nuisance_controls','tests.test_abstention_controls','tests.test_normalization_controls','tests.test_glyph_controls','tests.test_line_support'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 51 tests' in x.stderr
classes=['ring','hook','stem','double-hook'];templates=load('results/E136/v1/templates.json');masks={t['label']:np.asarray(Image.open(t['path']))==70 for t in templates};cutoffs=load('results/E138/v1/summary.json');truths=list(product(classes,[-10,0,10],[-.12,0,.12],[0,.8],[40,80,140],[0,12],[0,24]))+[('blank',0,0,0,140,t,s) for t,s in product([0,12],[0,24,60])]
def features(gray):
 hist=np.bincount(gray.ravel(),minlength=256).astype(float);n=gray.size;occupied=np.flatnonzero(hist);deg=len(occupied)==1
 if deg:threshold=int(occupied[0]);f=np.zeros_like(gray,dtype=bool)
 else:
  cum=np.cumsum(hist);first=np.cumsum(hist*np.arange(256));valid=(cum>0)&(cum<n);scores=np.full(256,-np.inf);scores[valid]=(first[-1]*cum[valid]-first[valid]*n)**2/(cum[valid]*(n-cum[valid]));threshold=int(np.argmax(scores));f=gray<=threshold
 vecs={}
 for arm in ['old','aspect']:
  canvas=np.zeros((64,64),dtype=float)
  if f.any():
   yy,xx=np.nonzero(f);tight=f[yy.min():yy.max()+1,xx.min():xx.max()+1];h,w=tight.shape
   if arm=='old':nw=nh=48
   else:scale=48/max(h,w);nw=max(1,round(w*scale));nh=max(1,round(h*scale))
   x0=(64-nw)//2;y0=(64-nh)//2;canvas[y0:y0+nh,x0:x0+nw]=np.asarray(Image.fromarray(tight.astype(np.uint8)*255).resize((nw,nh),Image.Resampling.NEAREST))>0
  vecs[arm]=canvas
 return vecs,dict(threshold=threshold,degenerate=deg,foreground_pixels=int(f.sum()),rejected=bool(deg or f.sum()<30))
ts={arm:{t['label']:features(np.asarray(Image.open(t['path'])))[0][arm] for t in templates} for arm in ['old','aspect']};rows=load(O/'scores.json');assert len(rows)==870;counts={a:dict(correct=0,wrong=0,rejected=0,blank_rejected=0) for a in ts}
for z,expected in zip(rows,truths):
 c,angle,shear,blur,contrast,texture,slope=expected;assert (z['truth'] or 'blank',z['angle'],z['shear'],z['blur'],z['contrast'],z['texture'],z['slope'])==expected;assert sha(z['path'])==z['sha256']
 im=Image.fromarray((masks[c]*255).astype(np.uint8)) if c!='blank' else Image.new('L',(64,64))
 if c!='blank':
  im=im.rotate(angle,resample=Image.Resampling.NEAREST,expand=False,fillcolor=0).transform((64,64),Image.Transform.AFFINE,(1,shear,-shear*31.5,0,1,0),resample=Image.Resampling.NEAREST,fillcolor=0)
  if blur:im=im.filter(ImageFilter.GaussianBlur(blur))
 alpha=np.asarray(im,dtype=float)/255;key=f'E139-v1|{c}|{angle}|{shear}|{blur}|{contrast}|{texture}|{slope}';seed=int.from_bytes(hashlib.sha256(key.encode()).digest()[:8],'big');assert z['recipe']['seed']==seed and z['recipe']['key']==key and z['recipe']['alpha_sum']==float(alpha.sum()) and z['recipe']['positive_alpha_pixels']==int((alpha>0).sum());base=np.broadcast_to(210+slope*(np.arange(64,dtype=float)-31.5)/63,(64,64));noise=np.random.default_rng(seed).integers(-texture,texture+1,size=(64,64),dtype=np.int16) if texture else np.zeros((64,64),dtype=np.int16);expectedgray=np.clip(np.rint(base+noise*(1-alpha)-contrast*alpha),0,255).astype(np.uint8);gray=np.asarray(Image.open(z['path']));assert np.array_equal(gray,expectedgray);assert z['recipe']['gray_min']==int(gray.min()) and z['recipe']['gray_max']==int(gray.max());vecs,gate=features(gray);assert gate==z['gate']
 for arm,v in vecs.items():
  a=z['arms'][arm];ds=[float(np.mean((v-ts[arm][cl])**2)) for cl in classes];assert ds==a['distances'] and a['tau']==cutoffs[arm]['tau'];ties=[i for i,d in enumerate(ds) if d==min(ds)];choice=None if gate['rejected'] or len(ties)!=1 else classes[ties[0]];accepted=choice is not None and min(ds)<=a['tau'];assert a['choice']==choice and a['accepted']==accepted and a['accepted_choice']==(choice if accepted else None) and a['tie']==(len(ties)>1)
  if c=='blank':counts[arm]['blank_rejected']+=not accepted
  elif not accepted:counts[arm]['rejected']+=1
  elif choice==c:counts[arm]['correct']+=1
  else:counts[arm]['wrong']+=1
s=load(O/'summary.json')
for arm,n in counts.items():
 a=s[arm];assert (a['correctly_accepted'],a['wrongly_accepted'],a['rejected_or_tied'],a['blank_rejected'])==(n['correct'],n['wrong'],n['rejected'],n['blank_rejected']);assert not a['primary_transport_prediction_pass']
for g in load(O/'factor_summary.json'):
 ns=[z for z in rows if z['truth'] is not None and z[g['factor']]==g['value']];assert len(ns)==g['n'] and g['correct']==sum(z['arms'][g['arm']]['accepted_choice']==z['truth'] for z in ns) and g['rejected']==sum(not z['arms'][g['arm']]['accepted'] for z in ns)
exe=load(O/'execution.json');priorhashes={z['sha256'] for z in load('results/E136/v1/scores.json')};assert sum(z['sha256'] in priorhashes for z in rows)==exe['baseline_pixel_hash_duplicates_of_E136']==5;assert r['frozen_utc']<exe['created_utc'];assert not exe['joint_primary_prediction_pass'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=51,independent_images=870,independent_gates=870,independent_distances=6960,independent_decisions=1740,factor_summaries=38,baseline_duplicate_images=5,prior_unique_hash_checks=len(prior),synthetic_only=True));print(load(O/'validation.json'))