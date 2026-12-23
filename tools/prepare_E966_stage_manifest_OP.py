from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
r=read('data/metadata/E966_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
spec=[('build','build_E966_OP.py','build'),('qualification','qualify_E966.py','qualification'),('outer_qualification','qualify_E966_outer.py','outer_qualification'),('freeze','freeze_E966.py','freeze'),('launch','issue_E966_launch_permit.py','launch_gate'),('final','final_E966.py','final'),('closure','close_E966.py','closure')];rows=[]
for phase,name,suffix in spec:
 p='tools/'+name;ast.parse((R/p).read_bytes().decode());rows.append(dict(phase=phase,script=p,script_sha256=sha(p),guard_tag='OP_E966_'+suffix+'_v1',version=1))
m=dict(version='OP007_STAGE_V1',scope='E966',guard_sha256=sha('tools/run_with_storage_base_guard_v4.py'),runtime_sha256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest(),stages=rows)
for phase,_,_ in spec:assert A(m,phase,R)==B(m,phase,R)
write('data/metadata/E966_stage_manifest.json',m);write('data/metadata/E966_stage_preparation.json',dict(utc=now(),manifest_SHA256=sha('data/metadata/E966_stage_manifest.json'),seven_checked_stages=True,both_planners_agree=True,no_source_or_pixel_stage=True));print('E966 seven checked local-only stage mappings prepared.')
