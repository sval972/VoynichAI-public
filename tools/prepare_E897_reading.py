from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,local,sha,now
B='results/E897/v1';g=read('logs/storage_resume_2026_10_03/OP_E897_retention_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events']
a=read(B+'/retention_audit.json');s=json.dumps(dict(scope='E897',P0=a['P0'],windows=a['windows'],whole_articles_complete=False,no_extra_access_or_window_rescue=True),ensure_ascii=True,indent=2)+'\n';assert len(s)<=200000
d=local(B+'/reading');d.mkdir(exist_ok=False);(d/'projection.txt').open('xb').write(s.encode('ascii'))
write(B+'/reading/intent.json',dict(utc=now(),retention_audit_SHA256=sha(B+'/retention_audit.json'),projection_SHA256=hashlib.sha256(s.encode('ascii')).hexdigest(),scalars=len(s),cap=200000,fixed_windows_only=True,exclusive_original_projection=True))
print('E897 one fixed-window projection prepared without display')
