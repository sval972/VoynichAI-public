from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E967_io as io
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
spec=[('build','build_E967_OP.py','build'),('qualification','qualify_E967.py','qualification'),('outer_qualification','qualify_E967_outer.py','outer_qualification'),('freeze','freeze_E967.py','freeze'),('launch','issue_E967_launch_permit.py','launch_gate'),('authorize','authorize_E967_call.py','authorize_call'),('final','final_E967.py','final'),('read_prepare','prepare_E967_reading.py','reading_prepare'),('read_return','record_E967_reading.py','reading_return'),('closure','close_E967.py','closure')];rows=[]
for p,h in io.read(io.REG)['bindings'].items():assert io.sha(p)==h,p
for phase,name,suffix in spec:
 p='tools/'+name;ast.parse(io.local(p).read_bytes().decode());rows.append(dict(phase=phase,script=p,script_sha256=io.sha(p),guard_tag='OP_E967_'+suffix+'_v1',version=1))
m=dict(version='OP007_STAGE_V1',scope='E967',guard_sha256=io.sha('tools/run_with_storage_base_guard_v4.py'),runtime_sha256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest(),stages=rows)
for phase,_,_ in spec:assert A(m,phase,R)==B(m,phase,R)
io.write('data/metadata/E967_stage_manifest.json',m);io.write('data/metadata/E967_stage_preparation.json',dict(utc=io.now(),manifest_SHA256=io.sha('data/metadata/E967_stage_manifest.json'),both_planners_agree=True,actual_BUILD_reserved_HEAD_after_release=True));print('E967 ten exact checked stages prepared; no HEAD or body request.')
