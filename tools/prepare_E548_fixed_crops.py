from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.fixed_base_tiff import crop_frame_zero
from src.imaging.exact_tiff_crop import save_verified_png
p=load('data/metadata/E548_preregistration.json');verify_bindings(p['bindings'])
assert load('data/metadata/E548_full_view_observation.json')['coarse_frame_compatible'] is True
assert load('results/E532/v3/independent_chunk_full_source_audit.json')['status']=='pass'
assert load('results/E545/v1/independent_selected_file_audit.json')['status']=='pass_exact_selected_bytes_metadata_scope'
audit=load('results/E547/native_pair/independent_comparison_audit.json');assert audit['status']=='pass'
pair=load('results/E547/native_pair/pair_comparison.json');assert pair['P1']=='PASS_EXACT_DECODED_PIXELS' or pair['P2']=='PASS_LIMITED_SPATIAL_DIAGNOSTIC'
binding=load('data/metadata/E547_pair_input_binding.json');verify_bindings(binding['bindings']);source=binding['selected_path']
out=Path('results/E548/v1');target=out/'prepared_crops.json';assert not target.exists()
freeze=Path('data/metadata/E548_native_view_input_binding.json');assert not freeze.exists()
paths=['data/metadata/E547_pair_input_binding.json','results/E547/native_pair/pair_comparison.json','results/E547/native_pair/independent_comparison_audit.json','data/metadata/E548_full_view_observation.json',source]
dump(freeze,dict(before_annotation_pixel_views=True,bindings={s:sha(s) for s in paths}))
frame,trace=crop_frame_zero(source,*p['dimensions'],[0,0,*p['dimensions']]);assert frame is not None
rows=[]
for route in p['routes']:
    name=route['identity'];row=dict(identity=name,source_path=source,source_SHA256=sha(source),trace=trace,core_box=route['core'],context_box=route['context'])
    for kind in ['context','core']:
        box=route[kind];crop=frame.crop(tuple(box));a=np.asarray(crop);base=np.asarray(frame)
        assert np.array_equal(a,base[box[1]:box[3],box[0]:box[2]])
        row[kind]=save_verified_png(crop,out/(name+'_'+kind+'_raw.png'))
        if kind=='core':
            display=np.repeat(np.repeat(a,4,axis=0),4,axis=1)
            for y in range(display.shape[0]):
                for x in range(display.shape[1]):assert np.array_equal(display[y,x],a[y//4,x//4])
            row['core_display']=save_verified_png(Image.fromarray(display),out/(name+'_core_display_4x.png'))
    rows.append(row)
dump(target,dict(status='READY_FOUR_FIXED_VIEWS',routes=rows,display_is_integer_repetition_only=True,no_manual_views_by_preparation=True))
