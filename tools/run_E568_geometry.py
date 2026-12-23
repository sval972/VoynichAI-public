from pathlib import Path
from datetime import datetime,timezone
import sys,time,unittest,io,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np,cv2
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.single_strip_u16 import decode,working
from src.imaging.affine_frame_registration import resized_frame_matrix
from tools.E568_fixed_pair_core import run_pair
p=load('data/metadata/E568_geometry_binding.json');verify_bindings(p['bindings']);runtime=load('data/metadata/E563_runtime.json');assert cv2.__version__==runtime['cv2_version']
for r in runtime['native_extensions']:assert sha(r['path'])==r['sha256']
stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromNames(['tests.test_single_strip_u16','tests.test_affine_frame_registration','tests.test_E442_image_frames']);test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);Path('results/E568/geometry').mkdir(parents=True,exist_ok=False);Path('results/E568/geometry/fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==24;reference=p['reference'];targetframe=dict(reference,role='target',originating_record='E564 source frame unchanged');reference_path=reference['working_path']
with Image.open(reference_path) as im:assert im.mode=='L';target=np.asarray(im).copy()
rows=[]
for spec in p['sources']:
    started=time.monotonic();root=Path(spec['root']);root.mkdir();raw,meta=decode(spec['raw_path']);digest=hashlib.sha256(raw.tobytes()).hexdigest();assert [meta['width'],meta['height']]==spec['dimensions']
    try:source,tone=working(raw)
    except ValueError as error:
        assert str(error)=='Fixed contrast interval is flat; no fallback';row=dict(identity=spec['identity'],status='REFUSED_FIXED_CONTRAST_FLAT',candidate_geometry_accepted=False,source_sample_SHA256=digest,no_manual_views=True);dump(root/'summary.json',row);rows.append(row);continue
    del raw;path=root/'source_working.png';Image.fromarray(source).save(path);frame=dict(role='source',source_path=spec['raw_path'],source_sha256=sha(spec['raw_path']),original_size=spec['dimensions'],working_size=[source.shape[1],source.shape[0]],working_path=path.as_posix(),working_sha256=sha(path),pixel_center_transform=resized_frame_matrix(spec['dimensions'],[source.shape[1],source.shape[0]]).tolist(),decoded_uint16_sample_sha256=digest,decode_metadata=meta,tone=tone);frames=[frame,targetframe];dump(root/'working_frames.json',frames);result=run_pair(source,target,frames,root);row=dict(identity=spec['identity'],status='PASS_EXECUTION',candidate_geometry_accepted=result['accepted'],body_seconds=time.monotonic()-started,no_manual_views=True,first_new_label_pixels_used_for_TRAIN_geometry_only=True);dump(root/'summary.json',row);rows.append(row);print(dict(identity=spec['identity'],accepted=result['accepted'],metrics=result['metrics']),flush=True)
dump(Path('results/E568/geometry/summary.json'),dict(status='COMPLETE_TWO_FIXED_GEOMETRY_ATTEMPTS',P3=all(r['candidate_geometry_accepted'] for r in rows),rows=rows,manual_views=0,protected_pages_opened=0,no_parameter_sweep=True))
