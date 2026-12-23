from pathlib import Path
import sys,hashlib,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
r=read('data/metadata/E974_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
spec=[('build','build_E974_OP.py','build'),('qualification','qualify_E974.py','qualification'),('outer_qualification','qualify_E974_outer.py','outer_qualification'),('freeze','freeze_E974.py','freeze'),('launch','issue_E974_launch_permit.py','launch_gate'),('authorize','authorize_E974_call.py','authorize_call'),('final','final_E974.py','final'),('read_prepare','prepare_E974_reading.py','reading_prepare'),('read_return','record_E974_reading.py','reading_return'),('closure','close_E974.py','closure')]
rows=[]
for phase,script,suffix in spec:
 p='tools/'+script;ast.parse((R/p).read_text('utf8'));rows.append(dict(phase=phase,script=p,script_sha256=sha(p),guard_tag='OP_E974_'+suffix+'_v1',version=1))
m=dict(version='OP007_STAGE_V1',scope='E974',guard_sha256=sha('tools/run_with_storage_base_guard_v4.py'),runtime_sha256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest(),stages=rows)
for phase,_,_ in spec:assert A(m,phase,R)==B(m,phase,R)
write('data/metadata/E974_stage_manifest.json',m);write('data/metadata/E974_stage_preparation.json',dict(utc=now(),before_qualification_or_actual_build=True,script_count=len(rows),both_independent_planners_agree=True,manifest_SHA256=sha('data/metadata/E974_stage_manifest.json'),actual_build_reserved_after_source_capture=True));print('E974 checked stage mappings prepared; actual build reserved until after the sole open.')
