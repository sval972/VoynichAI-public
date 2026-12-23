from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E138/v1');r=load('data/metadata/E138_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_abstention_controls','tests.test_normalization_controls','tests.test_glyph_controls','tests.test_line_support'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 41 tests' in x.stderr
s136=load('results/E136/v1/scores.json');s137=load('results/E137/v1/unknown_scores.json');rp=load('results/E137/v1/adaptive_replay.json');data=load(O/'scores_and_decisions.json');summaries=load(O/'summary.json');classes=['ring','hook','stem','double-hook']
def aspect(image):
 g=np.asarray(image.convert('L'));hist=np.bincount(g.ravel(),minlength=256);canvas=np.zeros((64,64),dtype=float)
 if np.count_nonzero(hist)==1:return canvas
 n=g.size;c=np.cumsum(hist);mu=np.cumsum(hist*np.arange(256));v=(c>0)&(c<n);a=np.full(256,-np.inf);a[v]=(mu[-1]*c[v]-mu[v]*n)**2/(c[v]*(n-c[v]));f=g<=int(np.argmax(a));yy,xx=np.nonzero(f);tight=f[yy.min():yy.max()+1,xx.min():xx.max()+1];h,w=tight.shape;nw=max(1,round(w*48/max(h,w)));nh=max(1,round(h*48/max(h,w)));x0=(64-nw)//2;y0=(64-nh)//2;canvas[y0:y0+nh,x0:x0+nw]=np.asarray(Image.fromarray(tight.astype(np.uint8)*255).resize((nw,nh),Image.Resampling.NEAREST))>0;return canvas
ts={t['label']:aspect(Image.open(t['path'])) for t in load('results/E136/v1/templates.json')}
for arm,z in data.items():
 assert len(z['known'])==360 and len(z['unsupported'])==11;assert len(z['decisions'])==371
 for index,q in enumerate(z['known']):
  orig=s136[index] if arm=='old' else rp[index];expected=orig['representations']['centered-binary'] if arm=='old' else orig
  assert q['distances']==expected['distances'] and q['base_choice']==expected['choice'] and q['truth']==orig['truth'];assert not q['gate_rejected'] and q['image_sha256']==sha(q['image_path'])
 for index,q in enumerate(z['unsupported']):
  assert q['truth'] is None and q['image_sha256']==sha(q['image_path'])
  if index<5:
   orig=s137[index];expected=orig['arms'][arm];assert q['distances']==expected['distances'] and q['base_choice']==expected['choice'] and q['gate_rejected']==orig['gate']['rejected']
  else:
   orig=s136[360+index-5];assert q['gate_rejected']==orig['gate']['rejected']
   if arm=='old':assert q['distances']==orig['representations']['centered-binary']['distances']
   else:
    v=aspect(Image.open(q['image_path']));ds=[float(np.mean((v-ts[c])**2)) for c in classes];assert ds==q['distances']
 tau=max(min(q['distances']) for q in z['known']);accepted=[]
 for q,d in zip(z['known']+z['unsupported'],z['decisions']):
  low=min(q['distances']);ties=[i for i,v in enumerate(q['distances']) if v==low];expected=not q['gate_rejected'] and len(ties)==1 and low<=tau;assert expected==d['accepted'] and low==d['nearest_distance'] and q['id']==d['id'];accepted.append(expected)
 sg=summaries[arm];passed=[min(q['distances']) for q in z['unsupported'] if not q['gate_rejected']];assert sg['tau']==tau==460/4096 and sg['known_retained_correct']==sum(accepted[:360])==360 and sg['unsupported_accepted']==sum(accepted[360:]) and sg['min_unsupported_gate_passed']==min(passed) and not sg['strict_score_separation_possible'] and not sg['primary_readiness_prediction_pass']
assert summaries['old']['unsupported_accepted']==3 and summaries['aspect']['unsupported_accepted']==1 and summaries['aspect']['min_unsupported_gate_passed']==368/4096
assert r['frozen_utc']<load(O/'execution.json')['created_utc'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=41,source_score_links=742,independent_decisions=742,exact_thresholds=2,new_blank_distances=24,prior_unique_hash_checks=len(prior),synthetic_adaptive_only=True));print(load(O/'validation.json'))