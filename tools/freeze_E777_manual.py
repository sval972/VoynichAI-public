from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((R/p).read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
assert not (R/'results/E777/v1/text').exists()
reg=read('data/metadata/E777_preregistration.json');cf=read('data/metadata/E777_code_freeze.json')
for freeze in [reg,cf]:
    for p,h in freeze['bindings'].items():assert sha(p)==h,p
paths=['results/E777/v1/manual_notes/01_Mentz1931.json','results/E777/v1/manual_notes/02_Schmitz1893.json'];notes=[read(p) for p in paths]
assert [n['id'] for n in notes]==[c['id'] for c in reg['cases']] and all(n['views_in_E777']==1 and n['unblinded_repeat'] for n in notes)
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_source_text=True,notes=notes,P1='MANUAL_LITERAL_STATUS_ONLY',independent_blind_reader=False,no_source_or_observer_error_attribution=True)
p='results/E777/v1/manual_observations.json'
with (R/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
paths.append(p)
with (R/'data/metadata/E777_manual_freeze.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_text=True,bindings={p:sha(p) for p in paths}),f,indent=2);f.write('\n')
print(json.dumps(dict(manual_views=2,frozen_before_text=True)))
