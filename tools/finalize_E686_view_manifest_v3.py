"""Retain V2 pixels and independently rebuild metadata after DPI JSON failure."""
from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from PIL.TiffImagePlugin import IFDRational
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E686_manifest_v3_repair_freeze.json')['bindings']);cfg=load('data/metadata/E686_preregistration.json');receipt=load('data/raw/external_herbals/E686_LJS62_f1r/receipt.json');assert sha(receipt['path'])==receipt['sha256'] and receipt['complete'];out=Path('results/E686/v1/VIEWS_V2');dest=out/'manifest_v3.json';assert not dest.exists()
def rational_pair(x):return [int(x.numerator),int(x.denominator)]
assert rational_pair(IFDRational(600,2))==[600,2]
with Image.open(receipt['path']) as im:
    im.seek(0);assert im.mode=='RGB' and list(im.size)==cfg['declared_dimensions'];im.load();raw=im.tobytes();w,h=im.size;rx,ry=w//40,h//40
    # Independent explicit coordinate formulas, no producer quadrant import.
    boxes=[(0,0,w//2+rx,h//2+ry),(w//2-rx,0,w,h//2+ry),(0,h//2-ry,w//2+rx,h),(w//2-rx,h//2-ry,w,h)]
    names=['top_left','top_right','bottom_left','bottom_right'];views=[]
    whole=out/'00_wholeleaf_display.png'
    with Image.open(whole) as display:assert max(display.size)<=2048;views.append(dict(order=0,path=whole.as_posix(),role='WHOLELEAF_RESAMPLED_DISPLAY',dimensions=list(display.size),sha256=sha(whole),pixel_sha256=sha256(display.tobytes()).hexdigest(),not_native_scale=True))
    for order,(name,box) in enumerate(zip(names,boxes,strict=True),1):
        p=out/(str(order).zfill(2)+'_'+name+'.png');a,b,c,d=box;expected=b''.join(raw[(y*w+a)*3:(y*w+c)*3] for y in range(b,d))
        with Image.open(p) as crop:assert crop.mode=='RGB' and crop.size==(c-a,d-b) and crop.tobytes()==expected
        views.append(dict(order=order,path=p.as_posix(),role='UNALTERED_SOURCE_PIXEL_QUADRANT',source_box=list(box),dimensions=[c-a,d-b],sha256=sha(p),pixel_sha256=sha256(expected).hexdigest(),source_rows_independently_verified=True))
    dpi=im.info.get('dpi');record=dict(source_file=receipt['path'],source_sha256=receipt['sha256'],decoded_dimensions=list(im.size),mode=im.mode,frames=im.n_frames,selected_frame=0,all_frame_metadata=load('results/E686/v1/all_tiff_frame_metadata.json'),decoder='Pillow '+__import__('PIL').__version__,source_pixel_sha256=sha256(raw).hexdigest(),dpi_exact_rationals=None if dpi is None else [rational_pair(x) for x in dpi],views=views,fixtures_passed=8,G1_source_dimensions_and_pixel_crops='PASS',utc=datetime.now(timezone.utc).isoformat(),repair='V2 all five PNG outputs retained; only previously unserializable TIFF DPI metadata is now exact rational pairs',before_any_pixel_view=True)
dump(dest,record);print(dict(G1='PASS',views=5,source_native_crops_checked=4,source_bytes=receipt['bytes']))
