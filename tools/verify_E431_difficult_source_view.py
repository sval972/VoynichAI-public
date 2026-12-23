from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from PIL import Image
import numpy as np
p=load('data/metadata/E431_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E431/v1');i=load(o/'image_binding.json');v=load('data/metadata/E431_view_receipt.json');a=load('data/metadata/E431_observations_v1.json');assert not (o/'independent_retention_audit.json').exists();assert sha(i['raw_path'])==i['raw_sha256'] and sha(i['PNG_path'])==i['PNG_sha256']
with Image.open(i['raw_path']) as raw,Image.open(i['PNG_path']) as copy:assert raw.mode==copy.mode==i['mode'] and list(raw.size)==list(copy.size)==i['size']==p['expected_size'] and np.array_equal(np.asarray(raw),np.asarray(copy))
assert v['requested_views']==1 and v['requested_detail']=='original' and v['path']==i['PNG_path'];assert a['primed_same_observer'] and a['new_transcription_created'] is False and a['physical_image_label_correspondence'] in ['SUPPORTED','CONTRADICTED','UNKNOWN'];assert a['no_crop_rotation_enhancement_OCR_or_label_changes'];dump(o/'independent_retention_audit.json',dict(status='pass',V1='PASS_EXACT_SOURCE_PIXELS_ROLE',V2='PASS_RECORDED_ONE_WHOLE_VIEW',V3=a['physical_image_label_correspondence'],vision_interpretation_not_independently_verified=True,view_receipt_is_documentation_not_browser_telemetry=True,no_native_protected_or_new_corpus_values=True));print(load(o/'independent_retention_audit.json'))
