from pathlib import Path
import json,hashlib,sys,subprocess
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR150_preflight import validate
read=lambda p:json.loads((R/p).read_text());q=read('results/LR150/v1/qualification.json');assert q['status']=='PASS' and len(q['actual_drivers'])==9
paths=[];guards=[]
for tag in ['LR150_registration_v1','LR150_qualification_v1']:
 for suffix in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suffix;assert (R/p).is_file() and (R/p).stat().st_size>0;paths.append(p)
 guards.append(read('logs/storage_resume_2026_10_03/'+tag+'_guard.json'))
assert validate(read('data/metadata/LR150_preregistration.json'),*guards)
assert not (R/'literature/notes/LR150').exists()
paths += [p.relative_to(R).as_posix() for p in R.glob('tools/*LR150*.py')]
paths += ['tools/LR144_policy.py','tools/LR144_reference.py','tools/LR143_policy.py','tools/LR143_reference.py','data/metadata/LR150_preregistration.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/LR150/v1').rglob('*') if p.is_file()]
commit=subprocess.check_output(['git','log','-1','--format=%H','--','data/metadata/LR150_preregistration.json'],cwd=R,text=True).strip();assert len(commit)==40
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_queries=True,registration_commit=commit,actual_registration_qualification_preflight=True,remote_search_tool_runtime_not_fingerprinted=True,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in sorted(set(paths))})
with (R/'data/metadata/LR150_code_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(dict(before_queries=True,bindings=len(set(paths)))))
