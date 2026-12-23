from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
for n in ['preregistration','code_freeze']:
    for p,h in json.loads((R/f'data/metadata/LR132_{n}.json').read_text())['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
out=R/'literature/notes/LR132';out.mkdir(exist_ok=False)
reg=json.loads((R/'data/metadata/LR132_preregistration.json').read_text())
with (out/'01_search_intent.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),kind='search',args=reg['search_arguments']),f,indent=2);f.write('\n')
print('LR132 exact search intent persisted')
