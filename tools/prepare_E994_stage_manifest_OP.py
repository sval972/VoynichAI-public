from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
for p,h in read('data/metadata/E994_preregistration.json')['bindings'].items():assert sha(p)==h,p
items=[('freeze','freeze_E994_OP.py','freeze'),('launch','issue_E994_launch_permit.py','launch_gate'),('build','build_E994_OP.py','build'),('qualification','qualify_E994_OP.py','qualification'),('closure','close_E994.py','closure')];rows=[]
for phase,name,suffix in items:
 p='tools/'+name;ast.parse((R/p).read_bytes().decode());rows.append(dict(phase=phase,script=p,script_sha256=sha(p),guard_tag='OP_E994_'+suffix+'_v1',version=1))
manifest=dict(version='OP007_STAGE_V1',scope='E994',guard_sha256=sha('tools/run_with_storage_base_guard_v4.py'),runtime_sha256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest(),stages=rows)
for phase,_,_ in items:assert A(manifest,phase,R)==B(manifest,phase,R)
write('data/metadata/E994_stage_manifest.json',manifest);write('data/metadata/E994_stage_preparation.json',dict(utc=now(),five_documentation_stages=True,no_new_experiment_or_source_pipeline=True,manifest_SHA256=sha('data/metadata/E994_stage_manifest.json')))
print('E994 five checked metadata-only documentation stages prepared; no paper build or source intake.')
