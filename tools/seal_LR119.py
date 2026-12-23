from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
assert json.loads((root/'results/LR119/v1/independent_audit.json').read_text())['status']=='PASS'
bindings=json.loads((root/'data/metadata/LR119_preregistration.json').read_text())['bindings']
bindings.update(json.loads((root/'results/LR119/v1/evidence_freeze.json').read_text())['source_bindings'])
paths=[p.relative_to(root).as_posix() for p in (root/'literature/notes/LR119').glob('*.json')]
note='LR119 separateOxfordMS233 trace:twofixedqueries, gift-list/magazine numbermatches rejected, secondempty; zeroopens/views. Witness/item/digitalroute NOT_READY, no absence/attribution claim. Threesourceanchors/frozenbindings checked; Royal/Oxford/Cambridge separate; scopeCLOSED.'
print(seal('LR119','reports/LR119_OXFORD_WITNESS_IDENTITY_REPORT.md',note,paths,
           'Official-domain manuscript identity search only; two wrong-source number matches and empty return',bindings))
