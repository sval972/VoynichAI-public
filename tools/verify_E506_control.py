from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
import cv2
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E506_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E506_pixel_binding_v1.json')['bindings']);o=Path('results/E506/v1');r=load(o/'source_copy_receipt.json');assert Path(p['source']).read_bytes()==Path(r['display_copy']).read_bytes()
bgr=cv2.imdecode(np.frombuffer(Path(p['source']).read_bytes(),dtype=np.uint8),cv2.IMREAD_COLOR);rgb=bgr[:,:,::-1].copy()
with Image.open(r['display_copy']) as im:assert np.array_equal(rgb,np.asarray(im.convert('RGB')))
assert hashlib.sha256(rgb.tobytes()).hexdigest()==r['RGB_pixel_sha256'] and list(rgb.shape[:2][::-1])==p['source_size']
dump(o/'independent_source_pixel_audit.json',dict(status='pass',source_id=p['source_id'],role='TRAIN',byte_identical=True,pixels_checked=int(rgb.shape[0]*rgb.shape[1]),opencv_vs_pillow=True,possible_shared_png_backend=True,not_independent_paleography=True,before_manual_view=True))
