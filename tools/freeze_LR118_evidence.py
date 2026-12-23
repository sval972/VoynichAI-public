from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
paths=[f'literature/notes/LR118/0{i}_archive_query.json' for i in [1,2]]
anchors=[]
for p in paths:
    r=json.loads((root/p).read_text());assert r['error'] is None
    literal='No results were found for the provided queries';assert r['result'].count(literal)==1
    start=r['result'].index(literal);anchors.append(dict(source=p,start=start,end=start+len(literal),literal=literal))
(root/'results/LR118/v1').mkdir(parents=True,exist_ok=False)
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_report=True,queries=2,opens=0,finds=0,views=0,
       managed_calls=2,candidates=[],P1='NOT_READY_NO_RETURNED_RECORD',P2='NOT_READY_NO_DELIVERY_LEAD',
       P3='PRIOR61_PAGE_AND57_OR67_CLAIMS_UNRESOLVED',anchors=anchors,
       source_bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths},
       limit='Empty registered queries, not global absence/unavailability or language evidence')
with (root/'results/LR118/v1/evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(queries=2,opens=0,anchors=2)))
