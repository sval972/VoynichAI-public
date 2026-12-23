from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E900_io import read,write,sha,local,now,BASE
from tools.E900_reader import text
g=read('logs/storage_resume_2026_10_03/OP_E900_final_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];s=text(read(BASE+'/independent_audit.json'));d=local(BASE+'/reading');d.mkdir(exist_ok=False);(d/'projection.txt').open('xb').write(s.encode('ascii'));write(BASE+'/reading/intent.json',dict(utc=now(),final_SHA256=sha(BASE+'/independent_audit.json'),projection_SHA256=hashlib.sha256(s.encode('ascii')).hexdigest(),scalars=len(s),cap=16000,exclusive_original_projection=True));print('E900 original bounded replay projection prepared, not displayed')
