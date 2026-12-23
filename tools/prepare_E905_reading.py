from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E905_io import read,write,sha,now,local,BASE,guard
from tools.E905_reader import render
guard('OP_E905_final_v1');a=read(BASE+'/independent_audit.json');text=render(a)
root=local(BASE+'/reading');root.mkdir(exist_ok=False)
(root/'projection.txt').write_bytes(text.encode('ascii'))
write(BASE+'/reading/intent.json',dict(utc=now(),audit_SHA256=sha(BASE+'/independent_audit.json'),
    projection_SHA256=sha(BASE+'/reading/projection.txt'),scalars=len(text),cap=24000,
    authored_whole_field_rendering_not_raw_entity=True,one_original_projection=True))
print('E905 one bounded original authored metadata projection prepared, not yet read.')
