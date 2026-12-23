from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
from PIL import Image
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard

p=load('data/metadata/E716_dimension_variance_v2_preregistration.json');verify_bindings(p['bindings']);check_guard('E716_DOCUMENTED_FOLIO_SOURCE_GET')
old=load('results/E716/v1/acquisition_receipt.json');original=load('data/metadata/E716_preregistration.json')
assert old['requested_url']==original['url'] and old['status']==200 and old['stream']['complete'] and old['visual_views']==0
headers={k.casefold():v for k,v in old['headers'].items()}
asset=headers['x-asset-id'];assert asset.endswith('vdc_100058663074.0x00003c')
source=Path(old['raw_path']);assert sha(source)==old['sha256']=='930f955743814ad0d9e4eb03badd7c75ac25efcd7a1c9a6d7596587dbdacf666'
with Image.open(source) as im:
    assert list(im.size)==p['actual_dimensions']==[691,1025] and im.format=='JPEG'
    assert [a-b for a,b in zip(im.size,p['metadata_dimensions'])]==[1,1]
    im.load();mode=im.mode;pixelhash=sha256(im.tobytes()).hexdigest()
out=Path('results/E716/v2');assert not out.exists();out.mkdir(parents=True)
verified=out/'source_verified.jpg';verified.write_bytes(source.read_bytes());assert sha(verified)==old['sha256']
record=dict(utc=datetime.now(timezone.utc).isoformat(),original_v1_source_gate=False,
    amended_v2_source_gate=True,original_receipt_unchanged=True,no_new_request=True,
    raw_source=source.as_posix(),source_sha256=old['sha256'],verified_image_path=verified.as_posix(),
    metadata_dimensions=p['metadata_dimensions'],actual_dimensions=p['actual_dimensions'],
    server_asset_id=asset,pixel_sha256=pixelhash,mode=mode,format='JPEG',
    variance_registered_before_visual=True,visual_views=0,unchanged_total_view_cap=1,
    source_pixels_altered=False,not_general_dimension_policy=True)
dump(out/'source_admission.json',record)
paths=[verified.as_posix(),(out/'source_admission.json').as_posix(),'tools/admit_E716_dimension_variance_v2.py']
dest=Path('data/metadata/E716_v2_admission_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_visual=True))
print('Specific variance admitted before view',p['actual_dimensions'],pixelhash)
