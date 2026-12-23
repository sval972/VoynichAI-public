from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
paths=['results/E752/v1/visual_observations.json','results/E752/v1/render_freeze.json',
       'results/E752/v1/render_audit.json','tools/freeze_E752_observations.py']
rows=json.loads((root/paths[0]).read_text(encoding='utf-8'))
assert len(rows['views'])==2 and sum(v['views'] for v in rows['views'])==2
assert [len(g['rows']) for g in rows['comparison_groups']]==[6,6,5]
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_gate_interpretation=True,
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E752_visual_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(observation_rows=17,view_count=2,frozen=True)))
