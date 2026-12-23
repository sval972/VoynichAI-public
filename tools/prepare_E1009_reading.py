from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1009_io as io
from tools.E1009_view import render
io.verify_inputs();io.guard('OP_E1009_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['all_owned_children_ended']
for p,h in a['bindings'].items():assert io.sha(p)==h,p
text=render(a['projection'],a['P0'],a['P1']);io.local(io.BASE+'/reading').mkdir(exist_ok=False);path=io.BASE+'/reading/common_ascii.txt';io.local(path).open('xb').write(text.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),path=path,SHA256=io.sha(path),ASCII_scalars=len(text),once=True,no_description_error_or_unselected_body_prose=True));print('E1009 bounded exact metadata/status view prepared.')
