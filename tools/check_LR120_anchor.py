from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
r=json.loads((root/'data/metadata/LR120_preregistration.json').read_text())
for p,h in r['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
a=r['source_anchor'];s=json.loads((root/a['source']).read_text())['result']
assert s[a['start']:a['end']]==a['literal']
assert all(w in a['literal'] for w in ['1 ) Valentin Rose','Ars Notaria','Hermes 8','1874','303-326'])
out=root/'results/LR120/v1';out.mkdir(parents=True,exist_ok=False)
q=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_PROVENANCE',source_anchor_exact=True,checked_bindings=len(r['bindings']),
 before_first_query=True,network_requests=0,producer_imports=False,registration_guard_deviation_not_repaired=True)
with (out/'prospective_anchor_check.json').open('x',encoding='utf-8') as f:json.dump(q,f,indent=2);f.write('\n')
print(json.dumps(q))
