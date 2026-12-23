from pathlib import Path
import sys,hashlib,gc
import cv2
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E486_preregistration.json');f=load('data/metadata/E486_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);cases=load('results/E486/v1/cases.json');receipts=load('results/E486/v1/receipts.json');checked=0;pixels=0
assert len(receipts)==2
for c,r,source in zip(cases,receipts,p['selected']):
 assert c['case']==r['case']==source['case'] and r['url']==source['request']['url'] and c['request']==source['request']
 path=Path(r.get('raw_path',r['partial_path']))
 if path.exists():assert path.stat().st_size==r['received_bytes'] and sha(path)==r.get('sha256',r.get('partial_sha256'))
 if c['status']!='READY':continue
 info=load(source['info_path']);w,h=c['dimensions'];sw,sh=info['width'],info['height'];assert w==4000 and h*sw-w*sh<=sw and w*sh-h*sw<=sw and h<=4000
 assert r['HTTP_status']==200 and c['raw_sha256']==r['sha256']
 bgr=cv2.imread(c['raw_image'],cv2.IMREAD_COLOR);assert bgr is not None and list(bgr.shape)==[h,w,3];hasher=hashlib.sha256()
 for row in bgr:hasher.update(row[:,::-1].tobytes())
 assert hasher.hexdigest()==c['RGB_decoded_sha256'];del bgr;gc.collect();checked+=1;pixels+=w*h
dump(Path('results/E486/v1/independent_image_audit.json'),dict(status='pass',ready_images=checked,RGB_pixels_checked=pixels,independent_OpenCV_decoder=True,possible_shared_libjpeg_backend=True,server_resampled_not_full_source=True,manual_views=0))
