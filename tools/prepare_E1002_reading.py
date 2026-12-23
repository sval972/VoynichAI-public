from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1002_io as io
from tools.E1002_view import render
io.permit();io.guard('OP_E1002_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['all_owned_children_ended']
for p,h in a['bindings'].items():assert io.sha(p)==h,p
s=render(a['projection'],a['P0'],a['P1']);io.local(io.BASE+'/reading').mkdir(exist_ok=False);p=io.BASE+'/reading/common_ascii.txt';io.local(p).open('xb').write(s.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),path=p,SHA256=io.sha(p),ASCII_scalars=len(s),once=True,source_window_scalars=4096,all_source_remainder_human_closed=True));print('E1002 one exact documentary window view prepared; no tail replay.')
