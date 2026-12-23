from pathlib import Path
import sys,hashlib,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
r=read('data/metadata/E955_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
spec=[('build','build_E955_OP.py','build'),('qualification','qualify_E955.py','qualification'),('outer_qualification','qualify_E955_outer.py','outer_qualification'),('freeze','freeze_E955.py','freeze'),('launch','issue_E955_launch_permit.py','launch_gate'),('final','final_E955.py','final'),('closure','close_E955.py','closure')]
entries=[]
for phase,script,suffix in spec:
 p='tools/'+script;ast.parse((R/p).read_text('utf8'));entries.append(dict(phase=phase,script=p,script_sha256=sha(p),guard_tag='OP_E955_'+suffix+'_v1',version=1))
m=dict(version='OP007_STAGE_V1',scope='E955',guard_sha256=sha('tools/run_with_storage_base_guard_v4.py'),runtime_sha256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest(),stages=entries)
for phase,_,_ in spec:assert A(m,phase,R)==B(m,phase,R)
write('data/metadata/E955_stage_manifest.json',m)
write('data/metadata/E955_stage_manifest_preparation.json',dict(utc=now(),before_build_or_qualification=True,script_count=len(entries),both_independent_planners_agree=True,manifest_SHA256=sha('data/metadata/E955_stage_manifest.json'),no_source_or_native_access=True))
print('E955 seven exact stage mappings checked before build; subsequent commands use manifest plus phase.')
