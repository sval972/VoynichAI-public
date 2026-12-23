from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
assert load('results/E757/v1/unit_test_result.json')['success']
assert load('results/E757/v1/gate_fixture_result.json')['success']
q=load('results/E757/v1/scientific_qualification.json');assert q['status']=='PASS' and q['patterns']==65536
assert not (root/'results/E757/v1/measurements').exists()
paths=['tools/measure_E757_controls.py','tools/audit_E757_measurements.py','tools/freeze_E757_measurement_code.py',
       'src/corpus/spatial_components.py','tools/spatial_component_oracle.py','tests/test_spatial_components.py',
       'tests/test_spatial_component_gates.py','tools/qualify_E757_components.py','tools/qualify_E757_gates.py',
       'data/metadata/E757_annotation_freeze.json','data/metadata/E757_qualification_code_freeze.json',
       'results/E757/v1/unit_test_result.json','results/E757/v1/gate_fixture_result.json',
       'results/E757/v1/scientific_qualification.json','logs/E757_qualification_supervisor.json']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_control_measurement=True,unit_fixtures=22,
       exhaustive_patterns=65536,qualified_components=q['components_checked'],
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E757_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen_paths=len(paths),fixtures=22,patterns=65536,before_control_measurement=True)))
