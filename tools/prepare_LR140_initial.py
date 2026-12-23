from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
for name in ['preregistration','code_freeze']:
    for p,h in json.loads((R/f'data/metadata/LR140_{name}.json').read_text())['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
d=R/'literature/notes/LR140';d.mkdir(exist_ok=False)
reg=json.loads((R/'data/metadata/LR140_preregistration.json').read_text())
with (d/'01_initial_intent.json').open('x',encoding='utf8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),kind='initial',args=reg['initial_arguments']),f,indent=2);f.write('\n')
print('LR140 explicit delegated-host root hypothesis intent persisted before source call')
