from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
obs=json.loads((root/'results/E758/v1/annotation_observations.json').read_text())
assert sum(v['views'] for v in obs['views'])==2 and not obs['component_measurement_executed']
assert obs['reference_and_point_complete'] and obs['point_function']=='UNKNOWN'
for key in ['reference','point']:
    b=obs[key+'_hint_detail'];dx,dy=obs['source_origin']
    assert [b[0]+dx,b[1]+dy,b[2]+dx,b[3]+dy]==obs[key+'_hint_source']
paths=['results/E758/v1/annotation_observations.json','data/metadata/E758_exposure_log.json',
       'results/E758/v1/source_admission.json','results/E758/v1/gate_qualification.json',
       'tools/freeze_E758_annotations.py','tools/audit_E758_source_admission.py',
       'src/corpus/retained_point_probe.py','tests/test_retained_point_probe.py']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_native_instrument_measurement=True,
       P1=obs['P1'],point_function='UNKNOWN',
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E758_annotation_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(views=2,P1=obs['P1'],frozen_paths=len(paths))))
