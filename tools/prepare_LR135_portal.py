from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
for n in ['preregistration','code_freeze']:
    for p,h in json.loads((R/f'data/metadata/LR135_{n}.json').read_text())['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
out=R/'literature/notes/LR135';out.mkdir(exist_ok=False);r=json.loads((R/'data/metadata/LR135_preregistration.json').read_text())
with (out/'01_portal_intent.json').open('x',encoding='utf8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),kind='portal',args=r['initial_arguments'],candidate_hypothesis_not_previously_verified=True),f,indent=2);f.write('\n')
print('LR135exactcandidateportalintent persisted')
