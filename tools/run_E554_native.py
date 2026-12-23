from pathlib import Path
from datetime import datetime,timezone
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.fixed_base_tiff import crop_frame_zero
from src.imaging.fixed_mark_connection import compute,contact_sheet
from src.imaging.exact_tiff_crop import save_verified_png
p=load('data/metadata/E554_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E554_code_stage_binding.json')['bindings']);verify_bindings(load('data/metadata/E554_qualification_output_binding.json')['bindings']);native=load('data/metadata/E554_native_input_binding.json');verify_bindings(native['bindings']);sources={s['image_id']:s for s in native['sources']};out=Path('results/E554/v1');out.mkdir(parents=True,exist_ok=False);entries={};rows={}
for identity,source in sources.items():
    cases=[r for r in p['cases'] if r['image_id']==identity];w,h=cases[0]['expected_dimensions'];frame,trace=crop_frame_zero(source['raw_path'],w,h,[0,0,w,h]);assert frame is not None and frame.mode=='RGB'
    for case in cases:
        annotation=case['annotation_id'];box=case['geometry']['result']['containing_pixel_box'];core=frame.crop(tuple(box));receipt=save_verified_png(core,out/(annotation+'_core_raw.png'));cost,result=compute(np.asarray(core));plane=cost.astype('<u2');luma_path=out/(annotation+'_integer_luma.npy')
        with luma_path.open('xb') as file:np.save(file,plane,allow_pickle=False)
        row=dict(annotation_id=annotation,image_id=identity,page=case['page'],source_TIFF_path=source['raw_path'],source_TIFF_SHA256=source['SHA256'],core_box=box,core=receipt,source_frame_trace=trace,luma_path=luma_path.as_posix(),luma_decoded_uint16_SHA256=hashlib.sha256(plane.tobytes()).hexdigest(),**result);rows[annotation]=row;entries[annotation]=dict(annotation_id=annotation,page=case['page'],original=core,result=result)
    frame.close()
ordered=[rows[c['annotation_id']] for c in p['cases']];display_entries=[entries[c['annotation_id']] for c in p['cases']];sheets=[]
for index in range(2):
    image,placements=contact_sheet(display_entries[4*index:4*index+4]);receipt=save_verified_png(image,out/('fixed_transfer_sheet_'+str(index+1)+'.png'));sheets.append(dict(index=index+1,image=receipt,placements=placements))
dump(out/'native_paths.json',dict(status='COMPLETE_ALL_FIXED_TARGET_PATHS',rows=ordered,sheets=sheets,no_parameter_changes_or_reseeding=True,manual_views_so_far=0));target=Path('data/metadata/E554_native_processing_exposure.json');assert not target.exists();dump(target,dict(utc=datetime.now(timezone.utc).isoformat(),original_TRAIN_groups=sorted({c['folio_group'] for c in p['cases']}),annotation_ids=[c['annotation_id'] for c in p['cases']],frame0_only_image_ids=sorted(sources,key=int),other_frame_or_SubIFD_pixels=False,new_manual_views=0,no_OCR_native_transcription_or_new_categorylabels=True))
