from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now,BASE
from tools.E896_reader import text
g=read('logs/storage_resume_2026_10_03/OP_E896_final_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events']
a=read(BASE+'/independent_audit.json');s=text(a);d=local(BASE+'/reading');d.mkdir(exist_ok=False)
(d/'projection.txt').open('xb').write(s.encode('ascii'))
write(BASE+'/reading/intent.json',dict(utc=now(),final_SHA256=sha(BASE+'/independent_audit.json'),projection_SHA256=hashlib.sha256(s.encode('ascii')).hexdigest(),scalars=len(s),scalar_cap=32000,exclusive_original_view=True))
print('E896 one bounded projection prepared; not displayed')
