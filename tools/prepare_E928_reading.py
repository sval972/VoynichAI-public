from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E928_io as io
def render(a):
 v={k:a[k]for k in ['P0','P1','prediction_pass','metadata','acquisition_summary','all_owned_children_ended']};s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if len(s)>(4000 if a['metadata']is None else 128000):raise ValueError('projection cap, no shorter rerender')
 return s
if __name__=='__main__':
 io.guard('OP_E928_final_v1');a=io.read(io.BASE+'/independent_audit.json');s=render(a);io.local(io.BASE+'/reading').mkdir(exist_ok=False)
 with io.local(io.BASE+'/reading/projection.txt').open('xb')as f:f.write(s.encode('ascii'))
 io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/independent_audit.json'),projection_SHA256=io.sha(io.BASE+'/reading/projection.txt'),projection_scalars=len(s),original_projection_only=True,field_whitelist_only=True,no_sourcebody_or_unsafe_URL_display=True))
 print('E928 one original bounded whitelistmetadata/outcome projection prepared, not read.')
