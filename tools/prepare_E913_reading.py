from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E913_io as io
from tools.E913_reader import render
io.guard('OP_E913_final_v1');a=io.read(io.BASE+'/independent_audit.json');text=render(a)
root=io.local(io.BASE+'/reading');root.mkdir(exist_ok=False)
with(root/'projection.txt').open('xb')as f:f.write(text.encode('ascii'))
io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/independent_audit.json'),
 projection_SHA256=io.sha(io.BASE+'/reading/projection.txt'),scalars=len(text),cap=12000,
 authored_whole_field_projection_not_raw_entity=True,one_original_projection=True))
print('E913 original bounded projection prepared, not yet read.')
