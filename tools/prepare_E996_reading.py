from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E996_io as io
from tools.E996_view import project
io.permit();io.guard('OP_E996_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['all_owned_children_ended']
for p,h in a['bindings'].items():assert io.sha(p)==h,p
text=project(a);io.local(io.BASE+'/reading').mkdir(exist_ok=False);file=io.BASE+'/reading/common_ascii.txt';io.local(file).open('xb').write(text.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),path=file,SHA256=io.sha(file),ASCII_scalars=len(text),original_once=True,only_aggregate_last_eligible_shape_metadata=True,no_source_text_or_coordinate_listing=True))
print('E996 one bounded target-only metadata reading prepared; no other repository path or payload displayed.')
