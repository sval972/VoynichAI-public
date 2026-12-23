from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E984_io as io
io.permit();io.guard('OP_E984_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['all_owned_children_ended']
for p,h in a['bindings'].items():assert io.sha(p)==h,p
value=dict(scope='E984',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],projection=a['projection'],original_final_SHA256=io.sha(io.BASE+'/independent_audit.json'),source_text_human_display=False,raw_cache_local_only=True,no_native_holdout_or_physical_abbreviation_inference=True)
text=json.dumps(value,ensure_ascii=True,indent=2)+'\n';assert len(text)<=4096
io.local(io.BASE+'/reading').mkdir(exist_ok=False);file=io.BASE+'/reading/common_ascii.txt';io.local(file).open('xb').write(text.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),path=file,SHA256=io.sha(file),ASCII_scalars=len(text),one_original_display=True,no_raw_source_characters=True))
print('E984 one small aggregate numerical summary prepared; no source text or alignment characters.')
