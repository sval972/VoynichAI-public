from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/qualify_E1060.py';s=(R/old).read_text();assert "root=io.BASE+'/qualification';io.local(root).mkdir(exist_ok=False)"in s
new='tools/qualify_E1060_v2.py';(R/new).open('x',encoding='utf8',newline='\n').write(s.replace("root=io.BASE+'/qualification';io.local(root).mkdir(exist_ok=False)","root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False)"))
write('data/metadata/E1060_qualification_v1_failure.json',dict(utc=now(),stage='OWNED_FIXTURE_ROOT_CREATION',error='missing_parent_directory',actual_managed_calls=0,actual_actors_started=0,original_path=old,original_SHA256=sha(old),replacement_path=new,replacement_SHA256=sha(new),original_log='logs/storage_resume_2026_10_03/OP_E1060_qualification_v1.log',original_log_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1060_qualification_v1.log')))
print('E1060 missing owned-root parent failure retained; v2 uses new qualified fixture root.')
