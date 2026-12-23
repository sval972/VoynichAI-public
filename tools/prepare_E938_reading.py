from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E938_io as io
io.guard('OP_E938_final_v1');a=io.read(io.BASE+'/independent_audit.json');projection={k:a[k]for k in ['P0','P1','prediction_pass','analysis','all_owned_children_ended','no_source_work_identity_or_annotation_admission','no_native_body_or_new_image']};s=json.dumps(projection,indent=2,ensure_ascii=True,allow_nan=False)+'\n';assert len(s)<=io.read(io.REG)['summary_scalar_cap'];io.local(io.BASE+'/reading').mkdir(exist_ok=False);io.local(io.BASE+'/reading/projection.txt').open('xb').write(s.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/independent_audit.json'),projection_SHA256=io.sha(io.BASE+'/reading/projection.txt'),projection_scalars=len(s),original_once=True,whole_registered_window=True,remainder_not_opened=True));print('E938originalwholewindow+metadata projection prepared, not read.')
