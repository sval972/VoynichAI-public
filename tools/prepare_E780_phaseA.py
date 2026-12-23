from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
for n in ['preregistration','phaseA_code_freeze']:
    for p,h in json.loads((R/f'data/metadata/E780_{n}.json').read_text())['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
out=R/'literature/notes/E780';out.mkdir(exist_ok=False);reg=json.loads((R/'data/metadata/E780_preregistration.json').read_text())
with (out/'01_candidate_intent.json').open('x',encoding='utf8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),kind='candidate',args=reg['phase_A_initial_arguments'],explicit_unverified_route_hypothesis=True),f,indent=2);f.write('\n')
print('E780exactunverifiedquery-buildercandidate intent persisted')
