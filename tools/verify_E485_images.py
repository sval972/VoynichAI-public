from pathlib import Path
import sys,json,hashlib,gc
import cv2
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E485_preregistration.json');f=load('data/metadata/E485_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);cases=load('results/E485/v1/cases.json');receipts=load('results/E485/v1/receipts.json');checked=0;pixels=0
assert len(receipts)<=4
for r in receipts:
 path=r.get('raw_path',r['partial_path']);q=Path(path)
 if q.exists():assert q.stat().st_size==r['received_bytes'] and sha(q)==r.get('sha256',r.get('partial_sha256'))
for c,record in zip(cases,p['selected']):
 assert c['case']==record['case'] and c['selection']==record['selection']
 if c['status']!='READY':continue
 i=c['case'];info=json.loads(Path('data/raw/E485_Indic_leaves/case'+str(i)+'_info.json').read_bytes());w,h=c['dimensions'];s=record['selection']
 assert [info['width'],info['height']]==[w,h]==s['image_dimensions'] and info['@id']==s['service']['@id'] and w*h<=120000000
 assert c['validated_request']['image_url']==s['image_url']+'/full/full/0/default.jpg'
 bgr=cv2.imread(c['raw_image'],cv2.IMREAD_COLOR);assert bgr is not None and list(bgr.shape)==[h,w,3]
 hasher=hashlib.sha256()
 for row in bgr:hasher.update(row[:,::-1].tobytes())
 assert hasher.hexdigest()==c['RGB_decoded_sha256'];del bgr;gc.collect();checked+=1;pixels+=w*h
dump(Path('results/E485/v1/independent_image_audit.json'),dict(status='pass',ready_images=checked,RGB_pixels_checked=pixels,raw_checksums_checked=len(receipts),independent_OpenCV_decoder=True,possible_shared_libjpeg_backend=True,manual_views=0))
