from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E934_io as io
io.guard('OP_E934_final_v1');a=io.read(io.BASE+'/independent_audit.json');projection={k:a[k]for k in ['P0','P1','prediction_pass','analysis','source_free','observer_image_emissions','all_owned_children_ended']};s=json.dumps(projection,ensure_ascii=True,indent=2)+'\n'
assert len(s)<=io.read(io.REG)['summary_scalar_cap'];io.local(io.BASE+'/reading').mkdir(exist_ok=False);io.local(io.BASE+'/reading/projection.txt').open('xb').write(s.encode('ascii'))
io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/independent_audit.json'),projection_SHA256=io.sha(io.BASE+'/reading/projection.txt'),projection_scalars=len(s),metadata_only_no_base64_or_image=True,original_once=True));print('E934oneboundedmetadata projection prepared, no image.')
