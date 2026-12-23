from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
changes=[]
for stem in ['common','worker','driver','lifecycle']:
 original='tools/E1011_'+stem+'_v2.py';s=(R/original).read_text();pairs=[('E1011_common_v2','E1011_common_v3'),('E1011_worker_v2','E1011_worker_v3'),('E1011_code_freeze_v2','E1011_code_freeze_v3'),('OP_E1011_launch_gate_v2','OP_E1011_launch_gate_v3'),('OP_E1011_freeze_v2','OP_E1011_freeze_v3'),('E1011_operational_v2_qualification','E1011_operational_v3_qualification')]
 if stem=='common':pairs.append(('class Grammar(Exception):pass\nclass Bound(Exception):pass','from tools.E1011_common import Grammar,Bound'))
 if stem=='lifecycle':pairs.append(("io.write(io.BASE+'/actual_config.json',dict(inputs=io.read(io.SPEC)['inputs']))","assert io.read(io.BASE+'/actual_config.json')==dict(inputs=io.read(io.SPEC)['inputs'])"))
 applied=[]
 for a,b in pairs:
  if a in s:s=s.replace(a,b);applied.append([a,b])
 dest='tools/E1011_'+stem+'_v3.py';(R/dest).open('x',encoding='utf8',newline='\n').write(s);changes.append(dict(original=original,original_SHA256=sha(original),new=dest,new_SHA256=sha(dest),literal_replacements=applied))
for name,method in [('freeze_E1011_v3','freeze'),('issue_E1011_launch_v3','launch'),('prepare_E1011_reading_v3','prepare'),('record_E1011_reading_v3','record'),('close_E1011_v3','close')]:
 (R/'tools'/(name+'.py')).open('x',encoding='utf8',newline='\n').write("from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1011_lifecycle_v3 import "+method+'\n'+method+'()\n')
old=(R/'tools/qualify_E1011_operational_v2.py').read_text();new=old.replace('E1011_common_v2','E1011_common_v3').replace('E1011_driver_v2','E1011_driver_v3').replace('E1011_worker_v2','E1011_worker_v3').replace('E1011_lifecycle_v2','E1011_lifecycle_v3').replace('operational_v2_v1','operational_v3_v1').replace('E1011_operational_v2_qualification','E1011_operational_v3_qualification').replace('E1011_operational_release_v2_preparation','E1011_operational_release_v3_preparation').replace('qualify_E1011_operational_v2.py','qualify_E1011_operational_v3.py')
(R/'tools/qualify_E1011_operational_v3.py').open('x',encoding='utf8',newline='\n').write(new)
write('data/metadata/E1011_operational_release_v3_preparation.json',dict(utc=now(),reason='Fresh v2 owned qualifier caught exception-class identity mismatch before process/source; retain v2 code/log/guard and absent qualifier result. v3 aliases original scientific exception classes, uses existing immutable actual config, new explicit gate/freeze identities. No source actors/permit or grammar/forecast/cap changes.',changes=changes,prior_preparation_SHA256=sha('data/metadata/E1011_operational_release_v2_preparation.json'),original_failed_operational_qualification_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1011_operational_v2_qualification_v1_guard.json')))
print('Prospective v3 preserves original exception identity and immutable cached configuration; no source parsed.')
