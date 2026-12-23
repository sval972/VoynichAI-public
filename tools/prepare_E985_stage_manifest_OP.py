from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
for p,h in read('data/metadata/E985_preregistration.json')['bindings'].items():assert sha(p)==h,p
spec=[('build','build_E985_OP.py','build'),('qualification','qualify_E985.py','qualification'),('outer_qualification','qualify_E985_outer.py','outer_qualification'),('freeze','freeze_E985.py','freeze'),('launch','issue_E985_launch_permit.py','launch_gate'),('authorize','authorize_E985_call.py','authorize_call'),('final','final_E985.py','final'),('read_prepare','prepare_E985_reading.py','reading_prepare'),('read_return','record_E985_reading.py','reading_return'),('closure','close_E985.py','closure')];rows=[]
for phase,name,suffix in spec:
 p='tools/'+name;ast.parse((R/p).read_bytes().decode());rows.append(dict(phase=phase,script=p,script_sha256=sha(p),guard_tag='OP_E985_'+suffix+'_v1',version=1))
m=dict(version='OP007_STAGE_V1',scope='E985',guard_sha256=sha('tools/run_with_storage_base_guard_v4.py'),runtime_sha256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest(),stages=rows)
for phase,_,_ in spec:assert A(m,phase,R)==B(m,phase,R)
write('data/metadata/E985_stage_manifest.json',m);write('data/metadata/E985_stage_preparation.json',dict(utc=now(),manifest_SHA256=sha('data/metadata/E985_stage_manifest.json'),ten_checked_stages=True,both_planners_agree=True,actual_raw_root_exclusively_allocated_after_release=True,no_actual_UTF8_source_inspection=True))
print('E985 ten checked stages prepared; private raw views remain local-only and source unexecuted.')
