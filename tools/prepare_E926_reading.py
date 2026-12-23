from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E926_io as io
def render(a):
 s=json.dumps({k:a[k]for k in ['P0','P1','projection','all_owned_children_ended']},ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if len(s)>128000:raise ValueError('projection cap, no shorter rerender')
 return s
if __name__=='__main__':
 io.guard('OP_E926_window_v1');a=io.read(io.BASE+'/window_audit.json');s=render(a);io.local(io.BASE+'/reading').mkdir(exist_ok=False)
 with io.local(io.BASE+'/reading/projection.txt').open('xb')as f:f.write(s.encode('ascii'))
 io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/window_audit.json'),projection_SHA256=io.sha(io.BASE+'/reading/projection.txt'),projection_scalars=len(s),source_window_scalars=a['projection']['window_scalars']if a['projection']else 0,unread_remainder_scalars=a['projection']['unread_remainder_scalars']if a['projection']else None,original_projection_only=True,remainder_not_authorized=True))
 print('E926 one original bounded managed-text projection prepared, not read.')
