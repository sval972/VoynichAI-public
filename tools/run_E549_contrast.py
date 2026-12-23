from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.box_moat_contrast import luma,routes,measure
from src.imaging.fixed_base_tiff import crop_frame_zero
p=load('data/metadata/E549_preregistration.json');verify_bindings(p['bindings']);assert load('results/E549/qualification/summary.json')['status']=='pass';assert load('results/E545/v1/independent_selected_file_audit.json')['status']=='pass_exact_selected_bytes_metadata_scope';assert load('results/E547/native_pair/independent_comparison_audit.json')['status']=='pass';pair=load('results/E547/native_pair/pair_comparison.json');assert pair['P1']=='PASS_EXACT_DECODED_PIXELS' or pair['P2']=='PASS_LIMITED_SPATIAL_DIAGNOSTIC'
binding=load('data/metadata/E547_pair_input_binding.json');verify_bindings(binding['bindings']);source=binding['selected_path'];target=Path('data/metadata/E549_native_input_binding.json');assert not target.exists();paths=[source,'data/metadata/E547_pair_input_binding.json','results/E547/native_pair/pair_comparison.json','results/E547/native_pair/independent_comparison_audit.json','results/E549/qualification/summary.json'];dump(target,dict(before_native_output=True,bindings={s:sha(s) for s in paths}))
frame,trace=crop_frame_zero(source,*p['dimensions'],[0,0,*p['dimensions']]);assert frame is not None and frame.mode=='RGB';a=luma(np.asarray(frame));out=Path('results/E549/v1');out.mkdir(parents=True,exist_ok=False);rows=[]
for row in p['fixed_rows']:
    values={}
    for name,box in routes(row['result']['containing_pixel_box'],*p['dimensions']).items():
        try:values[name]=dict(status='MEASURED',**measure(a,box))
        except ValueError as error:values[name]=dict(status='REFUSED_GEOMETRY',message=str(error),box=box)
    rows.append(dict(annotation_id=row['annotation_id'],routes=values))
complete=all(v['status']=='MEASURED' for row in rows for v in row['routes'].values());means={};wins=None
if complete:
    means={name:sum(row['routes'][name]['moat_minus_core_gray'] for row in rows)/len(rows) for name in rows[0]['routes']};wins=sum(row['routes']['H_MINUS_Y']['moat_minus_core_gray']>row['routes']['UNFLIPPED_Y']['moat_minus_core_gray'] for row in rows)
dump(out/'box_contrasts.json',rows);dump(out/'summary.json',dict(status='COMPLETE' if complete else 'REFUSED_AGGREGATE_INCOMPLETE_GEOMETRY',rows=len(rows),route_means=means,H_minus_y_strict_paired_wins=wins,P1=all(means['H_MINUS_Y']>v for k,v in means.items() if k!='H_MINUS_Y') if complete else 'NOT_EVALUATED',P2=wins>=p['P2_required_strict_wins'] if complete else 'NOT_EVALUATED',source_trace=trace,new_manual_views=0,not_ink_segmentation_or_coordinate_truth=True))
