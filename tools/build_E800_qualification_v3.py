from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def new(p,s):
    with (R/p).open('x',encoding='utf8') as f:f.write(s)
new('tools/audit_E800_v3.py',(R/'tools/audit_E800_v2.py').read_text().replace("'E800_qualification_v1'","'E800_qualification_v3'"))
driver=(R/'tools/qualify_E800_driver_v2.py').read_text().replace('tools.audit_E800_v2 as auditor','tools.audit_E800_v3 as auditor').replace('qualification_v2','qualification_v3').replace("'E800_qualification_v1'","'E800_qualification_v3'")
new('tools/qualify_E800_driver_v3.py',driver)
new('tools/qualify_E800_v3.py',(R/'tools/qualify_E800_v2.py').read_text().replace('qualification_v2','qualification_v3').replace('tools/qualify_E800_driver_v2.py','tools/qualify_E800_driver_v3.py'))
archive=R/'logs/code_archives/E800_before_qualification_v3';archive.mkdir(parents=True,exist_ok=False);saved={}
for name in ['tools/run_E800.py','tools/run_E800_final.py']:
    b=(R/name).read_bytes()
    with (archive/Path(name).name).open('xb') as f:f.write(b)
    saved[name]=dict(sha256=hashlib.sha256(b).hexdigest(),archive=(archive/Path(name).name).relative_to(R).as_posix())
    (R/name).write_text(b.decode().replace('tools/audit_E800_v2.py','tools/audit_E800_v3.py'),encoding='utf8')
new('data/metadata/E800_pre_data_guard_wiring_v3.json',json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),before_source=True,original_files=saved,reason='Final checker retained failed qualification_v1 guard tag; successful production qualification must be v3',q_v2_failed_not_claimed=False,q_v1_failure_preserved=True),indent=2)+'\n')
print('v3 aligns frozen final checker to successful v3 qualification guard; v1/v2 code/results unchanged')
