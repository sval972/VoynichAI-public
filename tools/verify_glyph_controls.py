from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,hashlib
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E136/v1');r=load('data/metadata/E136_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_glyph_controls','tests.test_line_support'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 24 tests' in x.stderr
classes=['ring','hook','stem','double-hook'];masks={}
for c in classes:
 im=Image.new('L',(64,64));d=ImageDraw.Draw(im)
 if c=='ring':d.ellipse((18,18,44,44),outline=255,width=5)
 if c=='hook':d.arc((18,14,44,46),90,330,fill=255,width=5)
 if c=='stem':d.line((31,14,31,48),fill=255,width=5)
 if c=='double-hook':
  for box in [(12,18,32,44),(32,18,52,44)]:d.arc(box,90,330,fill=255,width=5)
 masks[c]=np.asarray(im)>0

def independent_features(gray):
 hist=np.bincount(gray.ravel(),minlength=256);occupied=np.flatnonzero(hist);n=gray.size
 if len(occupied)==1:f=np.zeros_like(gray,dtype=bool);threshold=int(occupied[0]);degenerate=True
 else:
  total=sum(i*int(v) for i,v in enumerate(hist));left=ls=0;best=-1;threshold=None
  for i,v in enumerate(hist):
   left+=int(v);ls+=i*int(v)
   if 0<left<n:
    sc=(total*left-ls*n)**2/(left*(n-left))
    if sc>best:best=sc;threshold=i
  f=gray<=threshold;degenerate=False
 centered=np.zeros((64,64),dtype=float)
 if f.any():
  yy,xx=np.nonzero(f);small=f[min(yy):max(yy)+1,min(xx):max(xx)+1];centered[8:56,8:56]=np.asarray(Image.fromarray(small.astype(np.uint8)*255).resize((48,48),Image.Resampling.NEAREST))>0
 return {'raw':gray.astype(float)/255,'contrast':np.clip((float(np.median(gray))-gray.astype(float))/140,0,1),'centered-binary':centered},dict(threshold=threshold,degenerate=degenerate,foreground_pixels=int(f.sum()),rejected=bool(degenerate or f.sum()<30))

ts={}
for t in load(O/'templates.json'):
 assert sha(t['path'])==t['sha256'];g=np.asarray(Image.open(t['path']));expected=np.where(masks[t['label']],70,210).astype(np.uint8);assert np.array_equal(g,expected);ts[t['label']]=independent_features(g)[0]
rows=load(O/'scores.json');assert len(rows)==366;seen=set();correct={rep:0 for rep in ts[classes[0]]};wrong={rep:0 for rep in correct};blank_rejected=0;blank_choices={rep:0 for rep in correct}
for z in rows:
 assert z['id'] not in seen;seen.add(z['id']);assert sha(z['path'])==z['sha256'];c=z['truth'] or 'blank';mask=masks[c].copy() if c!='blank' else np.zeros((64,64),dtype=bool)
 if z['stroke']!='identity':
  padded=np.pad(mask,1,constant_values=False);neighbors=np.stack([padded[y:y+64,x:x+64] for y in range(3) for x in range(3)]);mask=neighbors.any(axis=0) if z['stroke']=='dilate' else neighbors.all(axis=0)
 shifted=np.zeros_like(mask);dy=z['dy'];dx=z['dx']
 for yy,xx in zip(*np.nonzero(mask)):
  if 0<=yy+dy<64 and 0<=xx+dx<64:shifted[yy+dy,xx+dx]=True
 key=f"E136-v1|{c}|{dx}|{dy}|{z['offset']}|{z['texture']}|{z['stroke']}";seed=int.from_bytes(hashlib.sha256(key.encode()).digest()[:8],'big');assert z['recipe']['seed']==seed and z['recipe']['key']==key and z['recipe']['mask_pixels']==int(shifted.sum());noise=np.random.default_rng(seed).integers(-z['texture'],z['texture']+1,size=(64,64),dtype=np.int16) if z['texture'] else np.zeros((64,64),dtype=np.int16);expected=np.clip(210+z['offset']+noise,0,255).astype(np.uint8);expected[shifted]=70+z['offset'];gray=np.asarray(Image.open(z['path']));assert np.array_equal(gray,expected)
 feat,gate=independent_features(gray);assert gate==z['gate']
 if c=='blank':blank_rejected+=gate['rejected']
 for rep in feat:
  distances=[float(np.mean((feat[rep]-ts[cl][rep])**2)) for cl in classes];assert distances==z['representations'][rep]['distances'];mins=[i for i,v in enumerate(distances) if v==min(distances)];choice=None if gate['rejected'] or len(mins)!=1 else classes[mins[0]];out=z['representations'][rep];assert choice==out['choice'] and out['tie']==(len(mins)>1) and out['nearest_classes']==[classes[i] for i in mins]
  if c!='blank':correct[rep]+=choice==c;wrong[rep]+=choice is not None and choice!=c
  else:blank_choices[rep]+=choice is not None
s=load(O/'summary.json');assert blank_rejected==s['blank_rejected']==3 and blank_choices==s['blank_false_assignments'];assert not s['primary_blank_safety_prediction_pass']
for rep in correct:assert correct[rep]==s['nonblank_results'][rep]['correct'] and wrong[rep]==s['nonblank_results'][rep]['wrong']
for g in load(O/'condition_summary.json'):
 group=[z for z in rows if z['truth'] is not None and z[g['factor']]==g['value']];assert g['n']==len(group) and g['correct']==sum(z['representations'][g['representation']]['choice']==z['truth'] for z in group)
assert r['frozen_utc']<load(O/'execution.json')['created_utc'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=24,independent_image_replays=370,independent_feature_gates=366,independent_distances=4392,condition_summaries=24,prior_unique_hash_checks=len(prior),synthetic_only=True));print(load(O/'validation.json'))