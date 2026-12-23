from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
paths=['src/corpus/spatial_components.py','tools/spatial_component_oracle.py','tests/test_spatial_components.py',
       'tools/qualify_E757_components.py','tools/freeze_E757_qualification_code.py',
       'data/metadata/E757_annotation_freeze.json','data/metadata/E757_preregistration.json']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_qualification=True,before_control_measurement=True,
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E757_qualification_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r,indent=2))
