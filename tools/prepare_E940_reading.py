from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E940_io as io
io.guard('OP_E940_final_v1');a=io.read(io.BASE+'/independent_audit.json');projection={k:a.get(k)for k in ['P0','P1','prediction_pass','metadata','acquisition_summary','all_owned_children_ended','limitations']};s=json.dumps(projection,indent=2,ensure_ascii=True,allow_nan=False)+'\n';assert len(s)<=io.read(io.REG)['summary_scalar_cap'];io.local(io.BASE+'/reading').mkdir(exist_ok=False);io.local(io.BASE+'/reading/projection.txt').open('xb').write(s.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/independent_audit.json'),projection_SHA256=io.sha(io.BASE+'/reading/projection.txt'),projection_scalars=len(s),original_once=True,selected_metadata_only_no_abstract_reference_fullraw=True));print('E940one originalboundedselectedmetadata projection prepared, not read.')
