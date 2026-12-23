from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
q=json.loads((root/'results/E762/v1/scientific_qualification.json').read_text());assert q['status']=='PASS' and q['tests']==12 and q['exhaustive_arrays']==4096
paths=['src/corpus/photometric_split.py','tests/test_photometric_split.py','tools/photometric_split_oracle.py',
 'tools/qualify_E762_split.py','tools/measure_E762_controls.py','tools/audit_E762_controls.py','tools/E762_independent_geometry.py','tools/freeze_E762_code.py',
 'results/E762/v1/scientific_qualification.json','data/metadata/E762_preregistration.json',
 'src/corpus/spatial_components.py','tools/spatial_component_oracle.py','results/E757/v1/crop_plan_v1.json',
 'data/metadata/E757_annotation_freeze.json','data/metadata/E757_code_freeze.json','results/E757/v1/scientific_qualification.json',
 'results/E757/v1/unit_test_result.json','results/E757/v1/gate_fixture_result.json','tools/run_with_storage_base_guard_v4.py']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_new_printed_pixel_reads=True,new_fixtures=12,exhaustive_arrays=4096,
 inherited_component_qualification='Unchanged E757,22fixtures/65536patterns/103696components, hash-bound, not rerun',
 float_comparison_tolerance=1e-12,photometric_arrays=25,constant_arrays=5,neighbor_arrays=5,
 bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E762_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen_paths=len(paths),before_pixels=True)))
