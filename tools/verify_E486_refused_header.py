from pathlib import Path
import sys,hashlib
from PIL import Image
import cv2
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E486_output_binding_v1.json')['bindings'])
c=load('results/E486/v1/cases.json')[1];r=load('results/E486/v1/receipts.json')[1];assert c['status']=='NOT_READY' and r['status']=='pass_source'
with Image.open(r['raw_path']) as im:
    dims=list(im.size);fmt=im.format;rgb=im.convert('RGB');rgbhash=hashlib.sha256(rgb.tobytes()).hexdigest();rgb.close()
bgr=cv2.imread(r['raw_path'],cv2.IMREAD_COLOR);assert bgr is not None and list(bgr.shape)==[dims[1],dims[0],3]
h=hashlib.sha256()
for row in bgr:h.update(row[:,::-1].tobytes())
assert h.hexdigest()==rgbhash and (dims[0]!=4000 or dims[1] not in c['request']['allowed_heights'])
dump(Path('results/E486/v1/refused_source_header_audit.json'),dict(status='pass',case=1,original_acquisition_refusal_preserved=True,format=fmt,actual_dimensions=dims,frozen_allowed_heights=c['request']['allowed_heights'],raw_sha256=sha(r['raw_path']),RGB_decoded_sha256=rgbhash,all_pixels_checked=dims[0]*dims[1],no_manual_views=True,outcome_informed_failure_diagnostic=True,possible_shared_libjpeg_backend=True))
print(dict(actual_dimensions=dims,allowed_heights=c['request']['allowed_heights'],refusal_preserved=True))
