from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E995_math_qualification import qualify
reg=read('data/metadata/E995_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
folder=R/'results/E995/v1/math_qualification';result=qualify(folder);assert result['status']=='PASS'and result['teacher_questions']==94080
assert sum(p.stat().st_size for p in folder.iterdir()if p.is_file())<32*2**20
write('results/E995/v1/math_qualification.json',dict(utc=now(),**result,algorithm_bindings={p:sha(p)for p in ['tools/E995_last_eligible_A.py','tools/E995_last_eligible_B.py','tools/E995_math_qualification.py','tools/qualify_E995_math_OP.py']},no_actual_native_or_resource_body_read=True))
print('E995 last-eligible mathematics PASS on94080owned teacher cases and independent short-output/old-inclusion checks; no actual native/resource cache decoded.')
