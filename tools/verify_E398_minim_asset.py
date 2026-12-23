from pathlib import Path
from datetime import datetime,timezone
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
reg=load('data/metadata/E398_preregistration.json');verify_bindings(reg['bindings']);check_guard('E398_minim_asset_fetch_v1');R=Path('results/E398/v1');r=load(R/'source_receipt.json');body=Path(r['raw_response_path']).read_bytes();assert r['raw_sha256']==sha(r['raw_response_path']) and r['body_bytes']==len(body) and r['url']==reg['source_url'] and r['requests']==1 and r['redirects_followed']==r['views']==r['crops']==0
if r['valid_jpeg']:
    assert r['status']==200 and len(body)<=reg['body_cap'] and Path(r['image_path']).read_bytes()==body and body[:2]==b'\xff\xd8';i=2;size=None
    while i<len(body):
        assert body[i]==255
        while body[i]==255:i+=1
        marker=body[i];i+=1
        if marker in [216,217] or 208<=marker<=215:continue
        length=int.from_bytes(body[i:i+2],'big');payload=body[i+2:i+length]
        if marker in [192,193,194,195,197,198,199,201,202,203,205,206,207]:size=[int.from_bytes(payload[3:5],'big'),int.from_bytes(payload[1:3],'big')];break
        if marker==218:break
        i+=length
    assert size==r['image_info']['size'] and size[0]*size[1]==r['image_info']['decoded_pixels']<=reg['pixel_cap']
    with Image.open(r['image_path']) as im:im.verify()
    freeze=Path('data/metadata/E398_view_freeze.json');assert not freeze.exists();dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={r['image_path']:sha(r['image_path'])},path=r['image_path'],source_size=size,one_whole_view=True,detail_requested='original',crops=0,primed_guide_word_and_count=True,no_independent_letter_or_minim_truth=True))
dump(R/'asset_validation.json',dict(status='pass',valid_jpeg=r['valid_jpeg'],independent_JPEG_marker_dimensions=r['valid_jpeg'],byte_identity_and_source_budget_checked=True,no_pixel_units_or_reading_evaluation=True));print(dict(status='pass',valid_jpeg=r['valid_jpeg'],source_size=r['image_info']['size'] if r['valid_jpeg'] else None))
