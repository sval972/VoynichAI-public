from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E978_io as io
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
spec=[('build','build_E978_OP.py','build'),('qualification','qualify_E978.py','qualification'),('outer_qualification','qualify_E978_outer.py','outer_qualification'),('freeze','freeze_E978.py','freeze'),('launch','issue_E978_launch_permit.py','launch_gate'),('authorize','authorize_E978_call.py','authorize_call'),('final','final_E978.py','final'),('read_prepare','prepare_E978_reading.py','reading_prepare'),('read_return','record_E978_reading.py','reading_return'),('closure','close_E978.py','closure')];rows=[]
for p,h in io.read(io.REG)['bindings'].items():assert io.sha(p)==h,p
for phase,name,suffix in spec:
 p='tools/'+name;ast.parse(io.local(p).read_bytes().decode());rows.append(dict(phase=phase,script=p,script_sha256=io.sha(p),guard_tag='OP_E978_'+suffix+'_v1',version=1))
m=dict(version='OP007_STAGE_V1',scope='E978',guard_sha256=io.sha('tools/run_with_storage_base_guard_v4.py'),runtime_sha256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest(),stages=rows)
for phase,_,_ in spec:assert A(m,phase,R)==B(m,phase,R)
io.write('data/metadata/E978_stage_manifest.json',m);io.write('data/metadata/E978_stage_preparation.json',dict(utc=io.now(),manifest_SHA256=io.sha('data/metadata/E978_stage_manifest.json'),both_planners_agree=True,actual_BUILD_reserved_GET_after_release=True));print('E978 ten exact checked stages prepared; no actual GET or blob request.')
