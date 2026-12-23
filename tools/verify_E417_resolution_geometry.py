from pathlib import Path
import sys,time,io,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E417_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E417_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E417/v1');records=load(R/'training_view_records.json');old=load('results/E402/v1/training_records.json');indices=load('results/E401/v1/pilot_row_selection.json')['row_indices'];ledger=load('results/E401/v1/source_role_ledger.json');views=dict(np.load(R/'training_views64.npz'));assert len(records)==len(old)==len(views)==32 and [z['row_index'] for z in records]==indices
for new,source in zip(records,old):
    for key in ['row_index','role','raw_image_path','raw_image_sha256','source_size','target_labels','target_codepoints']:assert new[key]==source[key]
    assert ledger[new['row_index']]['role']=='TRAIN' and sha(source['raw_image_path'])==source['raw_image_sha256'] and new['original_E402_status']==source['status']
    with Image.open(io.BytesIO(Path(source['raw_image_path']).read_bytes())) as image:
        assert list(image.size)==new['source_size'];ideal=round(image.width*64/image.height);width=max(2,min(2048,ideal));expected=np.array(image.convert('L').resize((width,64),Image.Resampling.BILINEAR),dtype=np.uint8)
    actual=views['row_'+str(source['row_index'])];minimum=len(source['target_labels'])+sum(a==b for a,b in zip(source['target_labels'],source['target_labels'][1:]));assert np.array_equal(expected,actual) and actual.shape==(64,width) and new['view_size']==[width,64] and new['T']==width//2 and new['minimum_T']==minimum and new['width_cap_compression']==(ideal>2048) and new['new_view_pixel_sha256']==hashlib.sha256(actual.tobytes()).hexdigest() and new['status']==('READY' if width//2>=minimum and source['target_labels'] else 'NOT_READY')
assert time.perf_counter()-start<300;dump(R/'independent_geometry_validation.json',dict(status='pass',rows=32,all_raw_hashes_unchanged=True,all_full_derived_pixels_and_geometry_exact=True,raw_labels_roles_alphabet_and_original_statuses_unchanged=True,ready=sum(z['status']=='READY' for z in records),manual_views_or_extra_decoder_or_protected_values=0,seconds=time.perf_counter()-start));print(load(R/'independent_geometry_validation.json'))
