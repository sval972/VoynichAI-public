from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
assert not (root/'src/corpus/spatial_components.py').exists()
obs=json.loads((root/'results/E757/v1/annotation_observations.json').read_text())
assert len(obs['views'])==6 and sum(v['views'] for v in obs['views'])==6
assert not obs['component_code_implemented_or_measured']
paths=['results/E757/v1/crop_plan_v1.json','results/E757/v1/crop_freeze.json','results/E757/v1/crop_audit.json',
       'results/E757/v1/annotation_source_audit.json','results/E757/v1/annotation_observations.json',
       'tools/prepare_E757_crops.py','tools/audit_E757_crops.py','tools/freeze_E757_annotations.py','data/metadata/E757_exposure_log.json']
paths += [p.relative_to(root).as_posix() for p in (root/'results/E757/v1/crops').glob('*.png')]
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_component_implementation=True,
       before_numerical_measurement=True,P1=obs['P1'],
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E757_annotation_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen_paths=len(paths),views=6,P1=obs['P1'])))
