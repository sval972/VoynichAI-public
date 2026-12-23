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
p=load('data/metadata/E547_preregistration.json');verify_bindings(p['bindings']);inputs=load('data/metadata/E547_pair_input_binding.json');verify_bindings(inputs['bindings']);assert load('data/metadata/folio_split.json')['f1']['split']=='train';out=Path('results/E547/native_pair');out.mkdir(parents=True,exist_ok=False);w,h=p['dimensions'];left,trace=crop_frame_zero(inputs['selected_path'],w,h,[0,0,w,h]);dump(out/'base_frame_trace.json',trace)
if left is None:dump(out/'pair_comparison.json',dict(status='REFUSED_BASE_POLICY_NO_PIXELS',trace=trace,P1='NOT_EVALUATED',P2='NOT_EVALUATED'));raise SystemExit(0)
with Image.open(inputs['primary_path']) as image:image.load();assert image.size==(w,h) and image.mode=='RGB';right=np.asarray(image).copy()
array=np.asarray(left);metrics=compare(array,right);allowed=load('results/E547/qualification/summary.json')['native_P2_interpretation_allowed'];dump(out/'pair_comparison.json',dict(status='pass_computation_not_semantic_validation',metrics=metrics,P1='PASS_EXACT_DECODED_PIXELS' if metrics['exact_same_mode_and_pixels'] else 'FAIL_EXACT_PIXEL_IDENTITY',P2='NOT_READY_QUALIFICATION_FAILED' if not allowed else 'PASS_LIMITED_SPATIAL_DIAGNOSTIC' if metrics['limited_spatial_diagnostic'] else 'FAIL_LIMITED_SPATIAL_DIAGNOSTIC',TIFF_frame0_mode=left.mode,primary_mode='RGB',TIFF_decoded_SHA256=hashlib.sha256(left.tobytes()).hexdigest(),primary_decoded_SHA256=hashlib.sha256(right.tobytes()).hexdigest(),no_transform_fitted=True,no_manual_views=True))
exposure=Path('data/metadata/E547_native_processing_exposure.json');assert not exposure.exists();dump(exposure,dict(utc=datetime.now(timezone.utc).isoformat(),original_TRAIN_group='f1',native_TIFF_frame=0,other_TIFF_frame_pixels=False,SubIFD_pixels=False,primary_Yale_canvas='1006076',purpose='Frozen photographic frame correspondence only',new_manual_views=0,no_OCR_transcription_or_language_model=True,source_files=[inputs['selected_path'],inputs['primary_path']]))
