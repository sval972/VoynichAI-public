from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
assert load('results/E758/v1/gate_qualification.json')['success']
assert load('results/E758/v1/annotation_observations.json')['P1']=='PASS_LOCALIZATION_ONLY_SINGLE_OBSERVER'
assert not (root/'results/E758/v1/measurements').exists()
paths=['tools/measure_E758_point.py','tools/audit_E758_point.py','tools/freeze_E758_measurement_code.py',
       'src/corpus/spatial_components.py','tools/spatial_component_oracle.py','src/corpus/retained_point_probe.py',
       'tests/test_retained_point_probe.py','tools/qualify_E758_gate.py','results/E758/v1/gate_qualification.json',
       'data/metadata/E758_annotation_freeze.json','data/metadata/E758_preregistration.json']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_native_instrument_measurement=True,gate_fixtures=11,
       E757_component_implementation_unchanged=True,
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E758_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen_paths=len(paths),gate_fixtures=11,before_native_measurement=True)))
