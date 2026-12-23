from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess
import numpy as np
from PIL import Image,ImageChops
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E134/v1');r=load('data/metadata/E134_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
fixtures=subprocess.run([sys.executable,'-m','unittest','tests.test_line_support'],capture_output=True,text=True);assert fixtures.returncode==0 and 'Ran 10 tests' in fixtures.stderr
rows=load(O/'profiles.json');cs=load(O/'crop_manifest.json');ledger=load('results/E123/v1/page_line_ledger.json')
for t,c in zip(r['targets'],cs):
 assert c['id']==t['id'] and c['box']==t['box'] and c['source_sha256']==sha(c['source']) and c['crop_sha256']==sha(c['crop_path']) and c['mask_sha256']==sha(c['mask_path'])
 im=Image.open(c['source']);assert list(im.size)==c['source_dimensions'];crop=im.crop(c['box']);assert ImageChops.difference(crop,Image.open(c['crop_path'])).getbbox() is None
 gray=np.asarray(crop.convert('L'));hist=np.bincount(gray.ravel(),minlength=256);n=int(hist.sum());total=sum(i*int(v) for i,v in enumerate(hist));left=ls=0;best=-1;bt=None
 for i,v in enumerate(hist):
  left+=int(v);ls+=i*int(v)
  if 0<left<n:
   score=(total*left-ls*n)**2/(left*(n-left))
   if score>best:best=score;bt=i
 assert bt==c['otsu_threshold'];mask=gray<=bt;assert np.array_equal(np.asarray(Image.open(c['mask_path'])),mask.astype(np.uint8)*255)
 counts=[sum(bool(mask[y,x]) for y in range(mask.shape[0])) for x in range(mask.shape[1])];active=[x>=2 for x in counts];indices=[i for i,v in enumerate(active) if v];lo=min(indices);hi=max(indices)+1
 for z in [x for x in rows if x['id']==t['id']]:
  assert z['column_counts']==counts and z['active']==active and z['ink_pixels']==int(mask.sum())
  runs=[];i=lo
  while i<hi:
   if active[i]:i+=1;continue
   start=i
   while i<hi and not active[i]:i+=1
   if i-start>=z['gap']:runs.append([start,i])
  intervals=[];a=lo
  for b,cend in runs:intervals.append([a,b]);a=cend
  intervals.append([a,hi]);assert intervals==z['segments'] and runs==z['separators']
  x0,y0,x1,y1=t['box'];assert z['source_segments']==[[x0+a,y0,x0+b,y1] for a,b in intervals]
 assert load(O/(t['id']+'_witnesses.json'))==[x for x in ledger if x['locus_id']==t['locus_id']]
 assert r['frozen_utc']<c['created_utc']
s=load(O/'summary.json');assert [list(z['counts'].values()) for z in s]==[[2,1,1],[6,3,1],[6,1,1]];assert all(not z['stable_count'] for z in s)
d=load(O/'decision.json');reviews=load(O/'manual_review.json');assert not d['primary_readiness_prediction_pass'] and all(not x['single_line'] for x in reviews)
prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=10,exact_crops=3,independent_thresholds=3,independent_segmentations=9,witness_records=6,manual_primed_review_not_independently_certified=True,prior_unique_hash_checks=len(prior),final_native_test_used=False));print(load(O/'validation.json'))