from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR151_preflight import validate
read=lambda p:json.loads((R/p).read_text());q=read('results/LR151/v1/qualification.json');assert q['status']=='PASS' and len(q['actual_driver_cases'])==10
paths=[];guards=[]
for tag in ['LR151_registration_v1','LR151_qualification_v1']:
 for suffix in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suffix;assert (R/p).is_file() and (R/p).stat().st_size>0;paths.append(p)
 guards.append(read('logs/storage_resume_2026_10_03/'+tag+'_guard.json'))
assert validate(read('data/metadata/LR151_preregistration.json'),*guards) and not (R/'literature/notes/LR151').exists()
assert subprocess.check_output(['git','rev-parse','--verify','811774f08^{commit}'],cwd=R,text=True).strip().startswith('811774f08')
paths += [p.relative_to(R).as_posix() for p in R.glob('tools/*LR151*.py')]+['tools/LR144_policy.py','tools/LR144_reference.py','data/metadata/LR151_preregistration.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/LR151/v1').rglob('*') if p.is_file()]
x=dict(utc=datetime.now(timezone.utc).isoformat(),registration_commit='811774f08',before_open=True,actual_registration_qualification_preflight=True,remote_managed_runtime_not_fingerprinted=True,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in sorted(set(paths))})
with (R/'data/metadata/LR151_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen_files=len(set(paths)),before_open=True)))
