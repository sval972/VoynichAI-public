from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
paths=['results/E755/v1/visual_observations.json','results/E755/v1/render_freeze.json','tools/freeze_E755_observations.py']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_final_audit=True,
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E755_visual_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(observations=6,views=2,frozen=True)))
