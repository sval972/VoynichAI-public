from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from src.imaging.glyph_controls import CLASSES
O=Path('results/E137/v1');r=load('data/metadata/E137_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_normalization_controls','tests.test_glyph_controls','tests.test_line_support'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 32 tests' in x.stderr

def support(im):
 a=np.asarray(im.convert('L'));hist=np.bincount(a.ravel(),minlength=256);n=a.size;cum=np.cumsum(hist);first=np.cumsum(hist*np.arange(256));valid=(cum>0)&(cum<n);scores=np.full(256,-np.inf);scores[valid]=(first[-1]*cum[valid]-first[valid]*n)**2/(cum[valid]*(n-cum[valid]));return a<=int(np.argmax(scores))
def norm(f,aspect):
 y,x=np.nonzero(f);b=f[y.min():y.max()+1,x.min():x.max()+1];h,w=b.shape
 if aspect:nw=max(1,round(48*w/max(h,w)));nh=max(1,round(48*h/max(h,w)))
 else:nw=nh=48
 out=np.zeros((64,64));xx=(64-nw)//2;yy=(64-nh)//2;out[yy:yy+nh,xx:xx+nw]=np.asarray(Image.fromarray(b.astype(np.uint8)*255).resize((nw,nh),Image.Resampling.NEAREST))>0;return out
oldts={};newts={}
for t in load('results/E136/v1/templates.json'):
 f=support(Image.open(t['path']));oldts[t['label']]=norm(f,False);newts[t['label']]=norm(f,True)
rows=load(O/'unknown_scores.json');assert len(rows)==5
for z in rows:
 im=Image.new('L',(64,64),210);d=ImageDraw.Draw(im);c=z['label']
 if c=='horizontal-bar':d.rectangle((14,29,48,33),fill=70)
 elif c=='wide-vertical-bar':d.rectangle((24,14,38,48),fill=70)
 elif c=='solid-square':d.rectangle((21,21,41,41),fill=70)
 elif c=='diagonal':d.line((16,16,46,46),fill=70,width=5)
 elif c=='plus':d.line((16,31,46,31),fill=70,width=5);d.line((31,16,31,46),fill=70,width=5)
 else:raise AssertionError(c)
 assert sha(z['path'])==z['sha256'];assert np.array_equal(np.asarray(im),np.asarray(Image.open(z['path'])));f=support(im);y,x=np.nonzero(f);assert z['source_bbox']==[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)] and z['foreground_pixels']==int(f.sum())
 for name,aspect,ts in [('old',False,oldts),('aspect',True,newts)]:
  v=norm(f,aspect);p=O/'unknown'/(c+'_'+name+'.png');assert np.array_equal(np.asarray(Image.open(p)),(v*255).astype(np.uint8));ds=[float(np.mean((v-ts[cl])**2)) for cl in CLASSES];a=z['arms'][name];assert ds==a['distances'] and min(ds)==a['minimum_distance'];ties=[i for i,q in enumerate(ds) if q==min(ds)];choice=None if z['gate']['rejected'] or len(ties)>1 else CLASSES[ties[0]];assert choice==a['choice']
 assert z['truth_outside_reference_classes'] and not z['gate']['rejected']
replay=load(O/'adaptive_replay.json');source={z['id']:z for z in load('results/E136/v1/scores.json')};assert len(replay)==360
for z in replay:
 assert z['source_sha256']==sha(z['source_path']);a=source[z['id']];assert a['truth']==z['truth'] and a['path']==z['source_path'];f=support(Image.open(z['source_path']));v=norm(f,True);ds=[float(np.mean((v-newts[cl])**2)) for cl in CLASSES];assert ds==z['distances'];assert z['choice']==CLASSES[int(np.argmin(ds))]==z['truth']
s=load(O/'summary.json');assert s['old_exact_collisions']==3 and s['aspect_exact_collisions']==0 and s['old_false_known_assignments']==s['aspect_false_known_assignments']==5 and s['aspect_correct']==360 and s['primary_counterexample_prediction_pass'] and not s['unknown_rejection_solved'];assert r['frozen_utc']<load(O/'execution.json')['created_utc']
prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=32,independent_constructed_images=5,exact_normalized_images=10,unknown_distances=40,adaptive_replayed_controls=360,replay_distances=1440,prior_unique_hash_checks=len(prior),synthetic_only=True));print(load(O/'validation.json'))