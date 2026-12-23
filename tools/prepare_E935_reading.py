from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E935_io as io
io.guard('OP_E935_final_v1');a=io.read(io.BASE+'/independent_audit.json');s=json.dumps({k:a[k]for k in ['P0','P1','prediction_pass','analysis','source_free','new_tool_calls','observer_image_emissions','all_owned_children_ended']},ensure_ascii=True,indent=2)+'\n';assert len(s)<=io.read(io.REG)['summary_scalar_cap'];io.local(io.BASE+'/reading').mkdir(exist_ok=False);io.local(io.BASE+'/reading/projection.txt').open('xb').write(s.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/independent_audit.json'),projection_SHA256=io.sha(io.BASE+'/reading/projection.txt'),projection_scalars=len(s),metadata_only=True,original_once=True));print('E935 oneboundedmetadata projection prepared.')
