from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
assert json.loads((root/'results/LR117/v1/independent_audit.json').read_text())['status']=='PASS'
bindings=json.loads((root/'data/metadata/LR117_preregistration.json').read_text())['bindings']
bindings.update(json.loads((root/'results/LR117/v1/evidence_freeze.json').read_text())['source_bindings'])
paths=[p.relative_to(root).as_posix() for p in (root/'literature/notes/LR117').glob('*.json')]
note='LR117 exact institutional holding trace:2queries/1open/4anchors. Cached61-page Mentz offprint lead; opened catalogue returned anti-bot HTML, no record/full-work route admitted. P1/P2NOT_READY,57/67 unresolved. No challenge interaction or Mentz/native/protected/image body; scopeCLOSED.'
print(seal('LR117','reports/LR117_MENTZ_INSTITUTIONAL_HOLDING_REPORT.md',note,paths,
           'Named-edition documentary delivery readiness only; cached holding claim unverified',bindings))
