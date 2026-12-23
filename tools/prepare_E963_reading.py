from pathlib import Path
import sys
import json
R = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E963_io import read,write,sha,now,guard,REG,BASE,local
guard('OP_E963_final_v1')
a = read(BASE+'/independent_audit.json')
text = json.dumps({k:a[k] for k in ['P0','P1','prediction_pass','projection','all_owned_children_ended']},
    ensure_ascii=True,indent=2,allow_nan=False)+'\n'
assert len(text) <= read(REG)['summary_scalar_cap']
local(BASE+'/reading').mkdir(exist_ok=False)
local(BASE+'/reading/projection.txt').write_bytes(text.encode('ascii'))
write(BASE+'/reading/intent.json',dict(utc=now(),audit_SHA256=sha(BASE+'/independent_audit.json'),
    projection_SHA256=sha(BASE+'/reading/projection.txt'),projection_scalars=len(text),
    source_window_scalars=a['projection']['window_scalars'] if a['projection'] else 0,
    unread_remainder_scalars=a['projection']['unread_remainder_scalars'] if a['projection'] else None,
    original_projection_only=True,source_remainder_not_authorized=True))
print('E963 one original bounded window projection prepared; not yet read.')
