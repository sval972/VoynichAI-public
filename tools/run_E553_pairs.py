from pathlib import Path
from datetime import datetime,timezone
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.fixed_base_tiff import crop_frame_zero
from src.imaging.fixed_frame_comparison import compare
binding=load('data/metadata/E553_pair_stage_binding.json');verify_bindings(binding['bindings']);verify_bindings(load('data/metadata/E553_asset_output_binding.json')['bindings']);cases=load('data/metadata/E553_asset_stage_binding.json')['cases'];assets={r['image_id']:r for r in load('results/E553/assets/summary.json')['cases']};audits={r['image_id']:r for r in load('results/E553/assets/independent_source_asset_audit.json')['cases']};out=Path('results/E553/pairs');out.mkdir(parents=True,exist_ok=False);rows=[]
for case in cases:
    identity=case['image_id'];asset=assets[identity]
    if not case['coverage']['source_acquisition_requested']:rows.append(dict(image_id=identity,page=case['page'],status='SKIPPED_NO_TARGET'));continue
    if asset['status']!='ASSETS_READY_METADATA_ONLY' or audits[identity]['status']!='PASS_EXACT_SELECTED_SOURCE_AND_PRIMARY_METADATA':rows.append(dict(image_id=identity,page=case['page'],status='REFUSED_SOURCE_ASSET_GATE'));continue
    w,h=case['expected_dimensions'];left,trace=crop_frame_zero(asset['TIFF_receipt']['raw_path'],w,h,[0,0,w,h])
    if left is None:rows.append(dict(image_id=identity,page=case['page'],status='REFUSED_FIXED_BASE_POLICY',trace=trace));continue
    with Image.open(asset['primary_receipt']['raw_path']) as image:image.load();assert image.size==(w,h) and image.mode=='RGB';right=np.asarray(image).copy()
    array=np.asarray(left);metrics=compare(array,right);record=dict(image_id=identity,page=case['page'],status='COMPLETE_FIXED_PHOTOGRAPHIC_COMPUTATION',metrics=metrics,P_exact=metrics['exact_same_mode_and_pixels'],P_limited=metrics['limited_spatial_diagnostic'],source_TIFF_path=asset['TIFF_receipt']['raw_path'],primary_JPEG_path=asset['primary_receipt']['raw_path'],TIFF_decoded_SHA256=hashlib.sha256(left.tobytes()).hexdigest(),primary_decoded_SHA256=hashlib.sha256(right.tobytes()).hexdigest(),base_trace=trace,no_manual_views_or_OCR=True);dump(out/(identity+'_pair.json'),record);rows.append(record)
requested=[r for r in rows if r['status']!='SKIPPED_NO_TARGET'];dump(out/'summary.json',dict(status='COMPLETE_FIXED_CASE_ATTEMPTS',cases=rows,requested_images=len(requested),P4_all_requested_limited_photographic_matches=all(r['status']=='COMPLETE_FIXED_PHOTOGRAPHIC_COMPUTATION' and r['P_limited'] for r in requested) if requested else 'NOT_EVALUATED',new_manual_views=0,no_semantic_or_character_truth=True));target=Path('data/metadata/E553_native_processing_exposure.json');assert not target.exists();dump(target,dict(utc=datetime.now(timezone.utc).isoformat(),original_TRAIN_groups=sorted({c['folio_group'] for c in cases}),frame0_only_image_ids=[r['image_id'] for r in rows if r['status']=='COMPLETE_FIXED_PHOTOGRAPHIC_COMPUTATION'],other_main_IFD_or_SubIFD_pixels=False,new_manual_views=0,no_OCR_transcription_feature_or_language_model=True))
