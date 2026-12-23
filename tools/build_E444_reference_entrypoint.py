from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
src=Path('tools/acquire_E440_institutional_foldout.py');before=sha(src);t=src.read_text(encoding='utf8');shared=t[t.index('class Redirect'):t.index('try:\n    info=get')];shared=shared.replace('E440','E444').replace('len(receipts)<2','len(receipts)<1')
head='''from pathlib import Path
import sys,time,urllib.request,urllib.error,urllib.parse,json,hashlib
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E444_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E444/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E444_TRAIN_reference');raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[];status='incomplete'
'''
tail='''try:
    image=get('P1_uv_reference.jpg',p['source_url'],p['maximum_image_bytes'],['image/jpeg','image/png']);from PIL import Image
    with Image.open(image) as im:assert im.width*im.height<=p['maximum_decoded_pixels'];im.load();size=list(im.size);mode=im.mode;fmt=im.format;pixels=hashlib.sha256(im.tobytes()).hexdigest()
    match=size==p['expected_size'];dump(o/'reference_binding.json',dict(source_path=image.as_posix(),sha256=sha(image),decoded_size=size,mode=mode,format=fmt,pixel_bytes_sha256=pixels,T2='PASS_AVAILABLE_EXPECTED_DIMENSIONS' if match else 'FAIL_OR_UNKNOWN',processed_candidate_not_physical_UV_or_glyph_truth=True,manual_views=0));status='pass'
except BaseException as e:dump(o/'failure.json',dict(type=type(e).__name__,message=str(e),requests=len(receipts)));raise
finally:dump(o/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,requests=len(receipts),received_bytes=sum(r['received_bytes'] for r in receipts),manual_views=0,no_other_source_or_API_request_or_annotation_changes=True))
print(dict(status=status,size=size,T2='PASS' if match else 'FAIL_OR_UNKNOWN'))
'''
dst=Path('tools/acquire_E444_reference_tile.py');assert not dst.exists();dst.write_text(head+shared+tail,encoding='utf8');assert sha(src)==before;dump(Path('data/metadata/E444_entrypoint_derivation.json'),dict(original_source_path=src.as_posix(),original_source_sha256=before,created_path=dst.as_posix(),created_sha256=sha(dst),original_preserved=True,shared_fixed_HTTP_transfer_code_only=True,separate_single_reference_request_and_no_views=True))
