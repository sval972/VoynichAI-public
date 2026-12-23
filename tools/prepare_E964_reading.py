from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E964_io as io
io.guard('OP_E964_build_v1');a=io.read(io.BASE+'/window_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['window_ready']
value={k:a[k]for k in ['P0','P1','all_owned_children_ended']};value['projection']=a['metadata']['projection'];value['one_common_body_two_programs_not_two_witnesses']=True
text=json.dumps(value,ensure_ascii=True,indent=2,allow_nan=False)+'\n';assert len(text)<=io.read(io.REG)['summary_scalar_cap']
io.local(io.BASE+'/reading').mkdir(exist_ok=False);path=io.BASE+'/reading/projection.txt';io.local(path).open('xb').write(text.encode('ascii'))
io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),window_audit_SHA256=io.sha(io.BASE+'/window_audit.json'),projection_path=path,projection_SHA256=io.sha(path),projection_scalars=len(text),source_window_scalars=a['metadata']['projection']['window_scalars'],unread_remainder_scalars=a['metadata']['projection']['unread_remainder_scalars'],one_common_window=True,original_once=True,no_other_source_context=True))
print('E964 one original common-body projection prepared; not yet humanread.')
