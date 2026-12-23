from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E904_io import read,write,sha,now,local,guard,BASE
from tools.E904_reader import render
guard('OP_E904_final_v1')
a=read(BASE+'/independent_audit.json')
text=render(a)
local(BASE+'/reading').mkdir(exist_ok=False)
local(BASE+'/reading/projection.txt').write_bytes(text.encode('ascii'))
write(BASE+'/reading/intent.json',dict(utc=now(),audit_SHA256=sha(BASE+'/independent_audit.json'),
    projection_SHA256=sha(BASE+'/reading/projection.txt'),scalars=len(text),cap=12000,
    bounded_derived_counts_and_gaps_not_full_source_score_table=True))
print('E904 one original bounded derived summary prepared, not yet read.')
