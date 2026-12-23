from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha,load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E436_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E436_acquired_source_binding_v1.json')['bindings'])
frame=load('results/E436/v1/source_frame.json');crop=load('results/E436/v1/crop_pixel_binding.json');assert frame['F2']=='PASS_DIMENSIONS_AND_SELECTED_ENVELOPE'
views=[dict(path=p,sha256=sha(p),requested_detail='original',tool='functions.exec/tools.view_image',ordinal=i+1,recorded_utc=datetime.now(timezone.utc).isoformat(),receipt_is_observer_record_not_independent_UI_telemetry=True) for i,p in enumerate([frame['image_path'],crop['path']])]
v=Path('data/metadata/E436_view_receipts.json');obs=Path('data/metadata/E436_visual_observations_v1.json');assert not v.exists() and not obs.exists();dump(v,views)
dump(obs,dict(recorded_utc=datetime.now(timezone.utc).isoformat(),frame_visual_agreement='SUPPORTED',same_primed_observer=True,physical_glyph_or_language_truth='UNKNOWN',original_Yale_scan_crop_binding='UNKNOWN',new_transcription_created=False,glyph_count_or_semantic_assignment_created=False,observations=['Whole image shows a folded illustrated sheet with several circular diagrams and writing arranged around and within them.','The predetermined region-1 crop contains the central circular diagram, writing and a horizontal fold crossing it.','The crop retains original color pixels, illustration and background; it is not a text-only or sign-only segment.'],inference='Dimension and coarse selected-region agreement support use as a candidate coordinate frame for a separate annotation audit.',limitations=['No boundary overlay was viewed; exact polygon-to-ink agreement was not judged.','No original institutional scan checksum, dated-source crop transform or independently blind paleographic agreement established.','Current JPEG may be derived; image and annotation authorship/provenance are not physical glyph truth.'],manual_views=2,no_extra_zoom_crop_rotation_enhancement_OCR_or_label_adoption=True))
print('Two bounded views recorded; physical boundaries and meanings remain unknown')
