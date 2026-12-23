from pathlib import Path
import sys,hashlib,cv2
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E488_preregistration.json');f=load('data/metadata/E488_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);r=load('results/E488/v1/receipt.json');s=load('results/E488/v1/source_readiness.json')
m=load('data/raw/E484_Indic_manifests/case1.json');matches=[(i,c) for i,c in enumerate(m['sequences'][0]['canvases']) if c.get('label')=='1v'];assert len(matches)==1;i,c=matches[0];body=c['images'][0]['resource'];assert i==p['selection']['canvas_ordinal'] and body['@id']==p['selection']['image_url'] and r['url']==body['@id']+'/full/4000,/0/default.jpg'
pixels=0
if s['status']=='READY':
 assert sha(s['raw_image'])==r['sha256'] and Path(s['raw_image']).stat().st_size==r['received_bytes'];w,h=s['dimensions'];sw,sh=body['width'],body['height'];assert w in [3999,4000] and abs(h*sw-w*sh)<=2*sw
 bgr=cv2.imread(s['raw_image'],cv2.IMREAD_COLOR);assert list(bgr.shape)==[h,w,3];hasher=hashlib.sha256()
 for row in bgr:hasher.update(row[:,::-1].tobytes())
 assert hasher.hexdigest()==s['RGB_decoded_sha256'];pixels=w*h
 with Image.open(s['raw_image']) as original,Image.open(s['view']) as actual:
  reference=original.convert('RGB').resize(tuple(s['view_dimensions']),Image.Resampling.LANCZOS);assert actual.mode=='RGB' and actual.size==(1800,(1800*h+w//2)//w) and actual.tobytes()==reference.tobytes()
  assert sha(s['view'])==s['view_sha256'] and hashlib.sha256(actual.tobytes()).hexdigest()==s['view_RGB_sha256'];reference.close()
dump(Path('results/E488/v1/independent_source_audit.json'),dict(status='pass',source_ready=s['status']=='READY',RGB_pixels_checked=pixels,source_order_and_exact_label_checked=True,shared_Pillow_resampler=True,independent_OpenCV_decoder_possible_shared_libjpeg=True,no_own_info_request=True,no_original_coordinate_projection=True))
