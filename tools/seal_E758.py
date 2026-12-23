from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
audit=json.loads((root/'results/E758/v1/independent_audit.json').read_text());assert audit['status']=='PASS'
g=json.loads((root/'logs/storage_resume_2026_10_03/E758_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
bindings={}
for name in ['E758_preregistration.json','E758_annotation_freeze.json','E758_code_freeze.json']:
    bindings.update(json.loads((root/'data/metadata'/name).read_text())['bindings'])
paths=['src/corpus/retained_point_probe.py','tests/test_retained_point_probe.py',
       'src/corpus/spatial_components.py','tools/spatial_component_oracle.py',
       'logs/project_state_archives/PROJECT_STATE_pre_E758_native_exposure.md']
note='E758 fixed native TRAIN point transfer FAIL at128/64/192. Primary point30pixels exists but largest reference is neighboring ink (IoU0);64reference/point unready;192foreground spans crop. TwofixednativeTRAINviews, no protected/textual-corpus parse or crop/threshold rescue.11fixtures and independent82component/35989membership/99000channel audit pass; fourguards clean. FunctionUNKNOWN; scopeCLOSED.'
print(seal('E758','reports/E758_RETAINED_TRAIN_POINT_MEASUREMENT_REPORT.md',note,paths,
           'One purposive native TRAIN physical instrument-transfer test, failed without semantic/family inference',bindings))
