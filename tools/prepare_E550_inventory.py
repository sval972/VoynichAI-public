from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.fixed_base_tiff import crop_frame_zero
from src.imaging.exact_tiff_crop import context_box,save_verified_png
from src.imaging.fixed_contact_sheet import make_sheet
p=load('data/metadata/E550_preregistration.json');verify_bindings(p['bindings']);assert load('results/E550/qualification/summary.json')['status']=='pass';assert load('results/E549/v1/independent_scalar_contrast_audit.json')['status']=='pass' and load('results/E549/v1/summary.json')['P1'] is True
binding=load('data/metadata/E547_pair_input_binding.json');verify_bindings(binding['bindings']);source=binding['selected_path'];target=Path('data/metadata/E550_native_input_binding.json');assert not target.exists();paths=[source,'data/metadata/E547_pair_input_binding.json','results/E549/v1/summary.json','results/E549/v1/independent_scalar_contrast_audit.json','results/E550/qualification/summary.json'];dump(target,dict(before_native_inventory_output=True,bindings={s:sha(s) for s in paths}))
frame,trace=crop_frame_zero(source,*p['dimensions'],[0,0,*p['dimensions']]);assert frame is not None and frame.mode=='RGB';out=Path('results/E550/v1');out.mkdir(parents=True,exist_ok=False);rows=[];entries=[]
for meta in p['fixed_rows']:
    identity=meta['annotation_id'];box=meta['result']['containing_pixel_box'];core=frame.crop(tuple(box));row=dict(annotation_id=identity,core_box=box,core=save_verified_png(core,out/(identity+'_core_raw.png')));context=None
    try:
        region=context_box(box,*p['dimensions']);context=frame.crop(region);row.update(context_status='READY',context_box=list(region),context=save_verified_png(context,out/(identity+'_context_raw.png')))
    except ValueError as error:row.update(context_status='REFUSED_OUT_OF_FRAME',context_box=None,reason=str(error))
    rows.append(row);entries.append(dict(annotation_id=identity,core=core,context=context))
sheets=[]
for index in range(3):
    image,positions=make_sheet(entries[index*5:index*5+5]);receipt=save_verified_png(image,out/('fixed_sheet_'+str(index+1)+'.png'));sheets.append(dict(index=index+1,image=receipt,placements=positions))
dump(out/'prepared_inventory.json',dict(status='READY_THREE_FIXED_SHEETS',source_path=source,source_SHA256=sha(source),source_trace=trace,rows=rows,sheets=sheets,manual_views_so_far=0,source_category_labels_unread=True))
