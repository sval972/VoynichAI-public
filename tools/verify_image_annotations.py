from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from src.imaging.annotation import validate_annotation
O=Path('results/E135/v1');r=load('data/metadata/E135_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_image_annotation','tests.test_line_support'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 22 tests' in x.stderr
lock=load(O/'annotation_lock.json');assert sha(lock['path'])==lock['sha256'] and lock['schema_sha256']==sha('src/imaging/annotation.py') and r['frozen_utc']<lock['frozen_utc'];docs=load(lock['path']);cs=load('results/E134/v1/crop_manifest.json');renders=load(O/'render_manifest.json');regions=overlap=0;ledger=load('results/E123/v1/page_line_ledger.json');panels=[]
for a,c,m in zip(docs,cs,renders):
 assert validate_annotation(a);assert a['source']['path']==c['source'] and a['source']['sha256']==sha(c['source']) and a['source']['dimensions']==c['source_dimensions'] and a['crop']['box']==c['box'];regions+=len(a['regions'])
 for w in a['witnesses']:
  assert sha(w['ledger_path'])==w['ledger_sha256'];orig=ledger[w['record_index']];assert orig['source_id']==w['source_id'] and orig['source_sha256']==w['source_sha256'] and orig['raw_source_lines']==w['raw_source_lines'] and orig['locus_id']==a['crop']['locus_id']
 im=Image.open(a['source']['path']).crop(a['crop']['box']).convert('RGB');source=np.asarray(im);panel=Image.open(m['path']).convert('RGB');assert sha(m['path'])==m['sha256'] and list(panel.size)==m['dimensions'] and m['annotation_sha256']==lock['sha256'] and lock['frozen_utc']<m['created_utc'];panels.append(panel)
 out=np.asarray(panel)[30:30+im.height,:im.width,:];allowed=np.zeros(source.shape[:2],dtype=bool);x0,y0,_,_=a['crop']['box']
 for region in a['regions']:
  l,t,rr,bb=region['box'];l-=x0;rr-=x0;t-=y0;bb-=y0
  allowed[t:min(t+2,bb),l:rr]=True;allowed[max(t,bb-2):bb,l:rr]=True;allowed[t:bb,l:min(l+2,rr)]=True;allowed[t:bb,max(l,rr-2):rr]=True
  if region['role']!='target-line-vicinity':overlap+=1
 changed=np.any(source!=out,axis=2);assert not np.any(changed & ~allowed),a['crop']['id']
combined=np.asarray(Image.open(O/'annotation_review.png').convert('RGB'));y=0
for p in panels:
 assert np.array_equal(combined[y:y+p.height,:p.width,:],np.asarray(p));y+=p.height
assert len(docs)==3 and regions==16 and overlap==13
prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=22,source_linked_lines=3,separate_witness_records=6,candidate_regions=16,overlapping_uncertainty_regions=13,source_crop_pixels_unchanged_outside_annotation_borders=True,exact_combined_panels=3,prior_unique_hash_checks=len(prior),geometry_independently_certified=False,OCR_truth_labels_created=False,final_native_test_used=False));print(load(O/'validation.json'))