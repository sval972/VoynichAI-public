from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
audit=json.loads((root/'results/E757/v1/independent_audit.json').read_text());assert audit['status']=='PASS'
g=json.loads((root/'logs/storage_resume_2026_10_03/E757_actual_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
bindings={}
for name in ['E757_preregistration.json','E757_annotation_freeze.json','E757_qualification_code_freeze.json','E757_code_freeze.json']:
    bindings.update(json.loads((root/'data/metadata'/name).read_text())['bindings'])
paths=['src/corpus/spatial_components.py','tools/spatial_component_oracle.py','tests/test_spatial_components.py','tests/test_spatial_component_gates.py']
note='E757 printed spatial instrument:all5endingrows/3thresholds pass fixed presence/order gates;6primedviews, supplied glyph bounds.22fixtures and all65536binary4x4patterns/103696components agree; actual independent audit reproduces15cases/27components/78040inkmemberships and877500cropchannelvalues. All6guards clean, no native/protected body. Not a decoder or natural handwriting accuracy; scopeCLOSED.'
print(seal('E757','reports/E757_SPATIAL_COMPONENT_MEASUREMENT_REPORT.md',note,paths,
           'Known-script printed-control geometric measurement under supplied boundaries; no native unit/language inference',bindings))
