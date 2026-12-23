from pathlib import Path
import sys,hashlib,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
r=read('data/metadata/E972_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
spec=[('build','build_E972_OP.py','build'),('qualification','qualify_E972.py','qualification'),('outer_qualification','qualify_E972_outer.py','outer_qualification'),('freeze','freeze_E972.py','freeze'),('launch','issue_E972_launch_permit.py','launch_gate'),('authorize','authorize_E972_call.py','authorize_call'),('final','final_E972.py','final'),('read_prepare','prepare_E972_reading.py','reading_prepare'),('read_return','record_E972_reading.py','reading_return'),('closure','close_E972.py','closure')]
rows=[]
for phase,script,suffix in spec:
 p='tools/'+script;ast.parse((R/p).read_text('utf8'));rows.append(dict(phase=phase,script=p,script_sha256=sha(p),guard_tag='OP_E972_'+suffix+'_v1',version=1))
m=dict(version='OP007_STAGE_V1',scope='E972',guard_sha256=sha('tools/run_with_storage_base_guard_v4.py'),runtime_sha256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest(),stages=rows)
for phase,_,_ in spec:assert A(m,phase,R)==B(m,phase,R)
write('data/metadata/E972_stage_manifest.json',m);write('data/metadata/E972_stage_preparation.json',dict(utc=now(),before_build_or_qualification=True,script_count=len(rows),both_independent_planners_agree=True,manifest_SHA256=sha('data/metadata/E972_stage_manifest.json'),no_query=True))
print('E972 ten exact checked stage mappings prepared before source-free qualification or query.')
