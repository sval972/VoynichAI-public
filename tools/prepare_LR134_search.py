from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
for n in ['preregistration','code_freeze']:
    for p,h in json.loads((R/f'data/metadata/LR134_{n}.json').read_text())['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
out=R/'literature/notes/LR134';out.mkdir(exist_ok=False);r=json.loads((R/'data/metadata/LR134_preregistration.json').read_text())
with (out/'01_search_intent.json').open('x',encoding='utf8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),kind='search',args=r['search_arguments']),f,indent=2);f.write('\n')
print('LR134 exact docs search intent persisted')
