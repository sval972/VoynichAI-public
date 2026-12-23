from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E933_io as io
q=io.read(io.BASE+'/view_helper_qualification.json');v=io.read(io.BASE+'/qualification/js_helpers/vectors.json');assert q['status']=='PASS'and q['helpers_SHA256']==v['helpers_SHA256']==io.sha('data/metadata/E933_view_helpers.js.txt')
f=v['fixture'];assert io.sha(f['path'])==f['SHA256']and io.local(f['path']).stat().st_size==f['bytes']
io.write(io.BASE+'/qualification/js_helpers/tool_intent.json',dict(utc=io.now(),exact_tool='view_image',call_args=dict(path=str(io.local(f['path'])),detail='original'),expected=f,one_owned_fixture_call_only=True,no_image_emission_to_observer=True,not_actual_source_or_view=True,helpers_SHA256=q['helpers_SHA256']))
io.write('data/metadata/E933_PNG_serialization_note.json',dict(utc=io.now(),prospective_before_actual_decode=True,source_JPEG_unchanged=True,PNG_stores_exact_numeric_RGB_pixels_only=True,EXIF_ICC_thumbnail_metadata_not_copied_to_derived_PNG=True,no_color_profile_conversion=True,colorimetry_not_certified=True,reason='Do not propagate any source embedded thumbnail/unmasked metadata into bounded displayed derivative; raw metadata remain in unchanged original.',no_view_extent_or_prediction_change=True))
print('Exclusive owned-tool fixture intent retained; no actual source use or image emitted.')
