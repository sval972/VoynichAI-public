from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
for p,h in read('data/metadata/E984_preregistration.json')['bindings'].items():assert sha(p)==h,p
spec=[('build','build_E984_OP.py','build'),('qualification','qualify_E984.py','qualification'),('outer_qualification','qualify_E984_outer.py','outer_qualification'),('freeze','freeze_E984.py','freeze'),('launch','issue_E984_launch_permit.py','launch_gate'),('final','final_E984.py','final'),('read_prepare','prepare_E984_reading.py','reading_prepare'),('read_return','record_E984_reading.py','reading_return'),('closure','close_E984.py','closure')];rows=[]
for phase,name,suffix in spec:
 p='tools/'+name;ast.parse((R/p).read_bytes().decode());rows.append(dict(phase=phase,script=p,script_sha256=sha(p),guard_tag='OP_E984_'+suffix+'_v1',version=1))
m=dict(version='OP007_STAGE_V1',scope='E984',guard_sha256=sha('tools/run_with_storage_base_guard_v4.py'),runtime_sha256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest(),stages=rows)
for phase,_,_ in spec:assert A(m,phase,R)==B(m,phase,R)
write('data/metadata/E984_stage_manifest.json',m);write('data/metadata/E984_stage_preparation.json',dict(utc=now(),manifest_SHA256=sha('data/metadata/E984_stage_manifest.json'),nine_checked_stages=True,both_planners_agree=True,no_actual_UTF8_alignment_yet=True))
print('E984 nine checked stages prepared; actual local text analysis remains frozen-launch-only.')
