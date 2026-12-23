from pathlib import Path
from datetime import datetime, timezone
import json, hashlib
root=Path(__file__).resolve().parents[1]
def load(p): return json.loads((root/p).read_text())
def sha(p): return hashlib.sha256((root/p).read_bytes()).hexdigest()
r=load('data/metadata/LR125_preregistration.json')
for p,h in r['bindings'].items(): assert sha(p)==h,p
s=load(r['source'])['result']
assert s[r['start']:r['end']]==r['literal_item_URL']
p='literature/notes/LR125/01_literal_Archive_item.json';n=load(p)
assert n['args']['open']==[{'ref_id':r['literal_item_URL']}]
needle='is not accessible via this tool.'
assert needle in n['result']
i=n['result'].index(needle)
out=root/'results/LR125/v1';out.mkdir(parents=True,exist_ok=False)
result=dict(utc=datetime.now(timezone.utc).isoformat(),P1='NOT_READY_INACCESSIBLE',P2='NOT_READY',P3='NOT_READY',
    managed_actions=1,ordinary_GETs=0,searches=0,finds=0,views=0,PDF_contents_admitted=False,
    original_rules_admitted=False,anchor=dict(source=p,start=i,end=i+len(needle),literal=needle),
    bindings={p:sha(p)},scope_closed=True)
with (out/'evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(dict(status='FROZEN_INACCESSIBLE',managed_actions=1)))
