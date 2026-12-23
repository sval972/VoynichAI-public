from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
import sys,unittest
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from src.corpus.fixed_leaf_quadrants import quadrant_boxes
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','acquisition_code_freeze','preparation_code_freeze']:verify_bindings(load('data/metadata/E686_'+n+'.json')['bindings'])
check_guard('E686_FIXED_MASTER_DELIVERY');suite=unittest.defaultTestLoader.discover('tests',pattern='test_fixed_leaf_quadrants.py');assert suite.countTestCases()==8 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
cfg=load('data/metadata/E686_preregistration.json');receipt=load('data/raw/external_herbals/E686_LJS62_f1r/receipt.json');assert receipt['complete'] and receipt['status']==200 and receipt['requested_url']==cfg['master_url'];assert sha(receipt['path'])==receipt['sha256'];out=Path('results/E686/v1/VIEWS');out.mkdir(parents=True,exist_ok=False)
with Image.open(receipt['path']) as im:
    assert list(im.size)==cfg['declared_dimensions'];assert im.mode=='RGB' and im.n_frames==1;im.load();source_bytes=im.tobytes();record=dict(source_file=receipt['path'],source_sha256=receipt['sha256'],decoded_dimensions=list(im.size),mode=im.mode,frames=im.n_frames,decoder='Pillow '+__import__('PIL').__version__,source_pixel_sha256=sha256(source_bytes).hexdigest(),dpi=im.info.get('dpi'),views=[])
    display=im.copy();display.thumbnail((2048,2048),Image.Resampling.LANCZOS);p=out/'00_wholeleaf_display.png';display.save(p);record['views'].append(dict(order=0,path=p.as_posix(),role='WHOLELEAF_RESAMPLED_DISPLAY',dimensions=list(display.size),sha256=sha(p),pixel_sha256=sha256(display.tobytes()).hexdigest(),not_native_scale=True))
    for order,(name,box) in enumerate(quadrant_boxes(*im.size),1):
        crop=im.crop(box);p=out/(str(order).zfill(2)+'_'+name+'.png');crop.save(p)
        # Independent source-byte row addressing, without Image.crop for reference.
        a,b,c,d=box;expected=b''.join(source_bytes[(y*im.width+a)*3:(y*im.width+c)*3] for y in range(b,d));assert crop.tobytes()==expected
        with Image.open(p) as decoded:assert decoded.mode=='RGB' and decoded.tobytes()==expected
        record['views'].append(dict(order=order,path=p.as_posix(),role='UNALTERED_SOURCE_PIXEL_QUADRANT',source_box=list(box),dimensions=list(crop.size),sha256=sha(p),pixel_sha256=sha256(expected).hexdigest(),source_rows_independently_verified=True))
assert sum(p.stat().st_size for p in out.iterdir())+Path(receipt['path']).stat().st_size<cfg['max_total_artifact_bytes'];record['utc']=datetime.now(timezone.utc).isoformat();record['fixtures_passed']=8;record['G1_source_dimensions_and_pixel_crops']='PASS';dump(out/'manifest.json',record);print(dict(G1='PASS',dimensions=record['decoded_dimensions'],views=len(record['views']),native_pixel_crops_verified=4,source_bytes=receipt['bytes']))
