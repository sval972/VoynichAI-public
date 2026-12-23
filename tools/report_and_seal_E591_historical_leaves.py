from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E591_preregistration.json','data/metadata/E591_output_freeze.json','data/metadata/E591_decode_recovery_v1_preregistration.json','data/metadata/E591_decode_recovery_v1_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E591_FIXED_HISTORICAL_IMAGE_ACQUISITION','E591_INDEPENDENT_IMAGE_PREVIEW_AUDIT','E591_SAVED_JPEG_DECODE_RECOVERY_V1','E591_INDEPENDENT_RECOVERY_PREVIEW_AUDIT']:check_guard(t)
a=load('results/E591/decode_recovery_v1/independent_image_preview_audit.json');assert a['admitted_sources']==0 and not a['P1'];dump(Path('results/E591/retention_validation.json'),dict(status='pass_preserved_strict_source_dimension_refusals',admitted=0,manual_views=0,P1=False,P2='NOT_EVALUATED_NO_ADMITTED_PREVIEWS',P3='NOT_EVALUATED',original_API_error_and_recovery_preserved=True,source_raw_GETs=2,no_native_pixels=True))
extras=['src/imaging/single_jpeg_preview.py','tests/test_single_jpeg_preview.py','literature/raw/E591_Pillow_image_api_open.json']+[p.as_posix() for p in Path('data/images/E591').iterdir() if p.is_file()]
print(seal('E591','reports/E591_FIXED_HISTORICAL_LEAF_READINESS_REPORT.md','E591 retains both exact historical JPEGs; optional-frame API recovery passes seven fixtures, but delivered 4000px widths fail original full-canvas dimensions. Zero manual views; documented server-size policy next.',extras,'Fixed known historical leaf acquisition, preserved strict technical refusals; no shape evidence',bindings))
