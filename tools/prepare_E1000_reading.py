from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1000_io as io
io.permit();io.guard('OP_E1000_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['all_owned_children_ended']
for p,h in a['bindings'].items():assert io.sha(p)==h,p
v={k:a[k]for k in ['P0','P1','prediction_pass','projection','complete_metadata_bytes_identical']};text=json.dumps(v,ensure_ascii=True,separators=(',',':'))+'\n';assert len(text)<=4096
io.local(io.BASE+'/reading').mkdir(exist_ok=False);p=io.BASE+'/reading/common_ascii.txt';io.local(p).open('xb').write(text.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),path=p,SHA256=io.sha(p),ASCII_scalars=len(text),once=True,only_checks_sizes_hashes_no_source_contents=True));print('E1000 bounded metadata-only view prepared.')
