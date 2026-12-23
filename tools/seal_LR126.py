from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((root/'results/LR126/v1/independent_audit.json').read_text())
assert a['status']=='PASS' and a['checked_bindings']==11 and a['searches']==2
g=json.loads((root/'logs/storage_resume_2026_10_03/LR126_final_audit_v1_guard.json').read_text())
assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b=json.loads((root/'data/metadata/LR126_preregistration.json').read_text())['bindings']
b.update(json.loads((root/'results/LR126/v1/evidence_freeze.json').read_text())['bindings'])
note='LR126 CLOSED:2fixed Greekcitation queries repeat admitted1931source, no new target primary identity/route;0opens/GETs/views. P0scopedprovenancePASS/P1P2NOT_READY, separate11binding/4anchor audit and3guardsPASS. Derivative candidate1927/page43 vs literal1929/page34 and separate Milne manual remain unadmitted leads, no citation repair/absence/rule/native claim.'
print(seal('LR126','reports/LR126_GREEK_WORD_NOTE_CITATION_TRACE_REPORT.md',note,
    [p.relative_to(root).as_posix() for p in (root/'literature/notes/LR126').glob('*.json')],
    'Fixed literal citation search unresolved; derivative candidate titles/conflicts retained without adoption',b))
