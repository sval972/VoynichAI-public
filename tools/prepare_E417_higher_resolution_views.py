from pathlib import Path
import sys,time,io,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E417_resolution_geometry import geometry
reg=load('data/metadata/E417_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();R=Path('results/E417/v1');assert not R.exists();R.mkdir(parents=True);old=load('results/E402/v1/training_records.json');ledger=load('results/E401/v1/source_role_ledger.json');indices=load('results/E401/v1/pilot_row_selection.json')['row_indices'];assert len(old)==32 and [z['row_index'] for z in old]==indices;views={};records=[]
for source in old:
    assert source['role']==ledger[source['row_index']]['role']=='TRAIN' and sha(source['raw_image_path'])==source['raw_image_sha256'];b=Path(source['raw_image_path']).read_bytes()
    with Image.open(io.BytesIO(b)) as image:
        assert list(image.size)==source['source_size'];g=geometry(image.width,image.height);a=np.array(image.convert('L').resize(tuple(g['view_size']),Image.Resampling.BILINEAR),dtype=np.uint8)
    minimum=len(source['target_labels'])+sum(a==b for a,b in zip(source['target_labels'],source['target_labels'][1:]));record=dict(row_index=source['row_index'],role='TRAIN',raw_image_path=source['raw_image_path'],raw_image_sha256=source['raw_image_sha256'],source_size=source['source_size'],original_E402_status=source['status'],target_labels=source['target_labels'],target_codepoints=source['target_codepoints'],new_view_pixel_sha256=hashlib.sha256(a.tobytes()).hexdigest(),minimum_T=minimum,status='READY' if g['T']>=minimum and source['target_labels'] else 'NOT_READY',**g);records.append(record);views['row_'+str(source['row_index'])]=a
dump(R/'training_view_records.json',records);np.savez_compressed(R/'training_views64.npz',**views);assert time.perf_counter()-start<300;dump(R/'geometry_summary.json',dict(status='complete_pending_audit',rows=32,ready=sum(z['status']=='READY' for z in records),old_infeasible_rows=[z['row_index'] for z in records if z['original_E402_status']=='CTC_INFEASIBLE'],new_minimum_T=min(z['T'] for z in records),new_maximum_T=max(z['T'] for z in records),new_maximum_width=max(z['view_size'][0] for z in records),rawtargets_alphabet_and_source_roles_unchanged=True,no_extra_decoder_or_manual_view_or_protected_values=True,seconds=time.perf_counter()-start));print(load(R/'geometry_summary.json'))
