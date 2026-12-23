from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
for p,h in read('data/metadata/E987_preregistration.json')['bindings'].items():assert sha(p)==h,p
spec=[('build','build_E987_OP.py','build'),('qualification','qualify_E987.py','qualification'),('outer_qualification','qualify_E987_outer.py','outer_qualification'),('freeze','freeze_E987.py','freeze'),('launch','issue_E987_launch_permit.py','launch_gate'),('authorize','authorize_E987_call.py','authorize_call'),('final','final_E987.py','final'),('read_prepare','prepare_E987_reading.py','reading_prepare'),('read_return','record_E987_reading.py','reading_return'),('closure','close_E987.py','closure')];rows=[]
for phase,name,suffix in spec:
 p='tools/'+name;ast.parse((R/p).read_bytes().decode());rows.append(dict(phase=phase,script=p,script_sha256=sha(p),guard_tag='OP_E987_'+suffix+'_v1',version=1))
m=dict(version='OP007_STAGE_V1',scope='E987',guard_sha256=sha('tools/run_with_storage_base_guard_v4.py'),runtime_sha256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest(),stages=rows)
for phase,_,_ in spec:assert A(m,phase,R)==B(m,phase,R)
write('data/metadata/E987_stage_manifest.json',m)
write('data/metadata/E987_stage_preparation.json',dict(utc=now(),version=2,manifest_SHA256=sha('data/metadata/E987_stage_manifest.json'),ten_checked_OP007_stages=True,both_planners_agree=True,source_acquisition_separate_frozen_guard=dict(script='tools/acquire_E987.py',script_SHA256=sha('tools/acquire_E987.py'),guard_tag='OP_E987_source_v1',after_terminal_launch_and_authorization_before_final=True),original_v1_refused_unsupported_source_phase_before_manifest_write=True,original_failed_script_and_guard_preserved=True,no_source_request=True))
print('E987 ten OP007 stages and separate exact frozen source-acquisition guard recorded; no source request.')
