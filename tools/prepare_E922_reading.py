from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E922_io as io
def render(a):
 out={k:a[k]for k in ['P0','P1','prediction_pass','all_owned_children_ended']};m=copy.deepcopy(a['analysis'])
 if m is not None:
  for row in m['named_matches']+([m['first_named_candidate']]if m['first_named_candidate']else[])+([m['selected_named_pointer']]if m['selected_named_pointer']else[]):
   if not row['eligible']:row['raw_href']='WHOLE_HREF_OMITTED_UNSAFE_OR_UNRESOLVED'
 out['analysis']=m;text=json.dumps(out,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if len(text)>65536:raise ValueError('original projection cap, no shorter rerender')
 return text
def actual():
 io.guard('OP_E922_final_v1');a=io.read(io.BASE+'/independent_audit.json');text=render(a);io.local(io.BASE+'/reading').mkdir(exist_ok=False)
 with io.local(io.BASE+'/reading/projection.txt').open('xb')as f:f.write(text.encode('ascii'))
 io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/independent_audit.json'),projection_SHA256=io.sha(io.BASE+'/reading/projection.txt'),
  projection_scalars=len(text),original_once=True,pointer_only_no_other_sourcebody_or_anchorlist=True))
 print('E922original bounded pointer-only projection prepared, not read.')
if __name__=='__main__':actual()
