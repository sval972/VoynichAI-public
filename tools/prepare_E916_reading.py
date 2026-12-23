from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E916_io as io
from tools.E916_reader import render
io.guard('OP_E916_final_v1');a=io.read(io.BASE+'/independent_audit.json');text=render(a);io.local(io.BASE+'/reading').mkdir()
with io.local(io.BASE+'/reading/projection.txt').open('xb')as f:f.write(text.encode('ascii'))
io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/independent_audit.json'),projection_SHA256=io.sha(io.BASE+'/reading/projection.txt'),
 scalars=len(text),cap=8000,one_original_authored_projection=True,no_other_source_blocks_HTML_or_network=True))
print('E916 one original bounded local pointer projection prepared, not yet read.')
