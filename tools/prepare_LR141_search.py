from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
for name in ['preregistration','code_freeze']:
    for p,h in json.loads((R/f'data/metadata/LR141_{name}.json').read_text())['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
d=R/'literature/notes/LR141';d.mkdir(exist_ok=False)
reg=json.loads((R/'data/metadata/LR141_preregistration.json').read_text())
with (d/'01_search_intent.json').open('x',encoding='utf8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),kind='search',args=reg['search_arguments']),f,indent=2);f.write('\n')
print('LR141 exact search intent persisted; no source call made')
