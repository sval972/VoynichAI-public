from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E973_io as io
io.guard('OP_E973_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];v={k:a[k]for k in ['P0','P1','prediction_pass','projection','all_owned_children_ended']};text=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n';assert len(text)<=io.read(io.REG)['projection_scalar_cap'];io.local(io.BASE+'/reading').mkdir(exist_ok=False);p=io.BASE+'/reading/projection.txt';io.local(p).open('xb').write(text.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/independent_audit.json'),projection_path=p,projection_SHA256=io.sha(p),projection_scalars=len(text),original_once=True,raw_headers_and_private_error_not_displayed=True));print('E973 one safe original metadata projection prepared, not yet read.')
