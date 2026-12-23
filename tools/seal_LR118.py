from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
assert json.loads((root/'results/LR118/v1/independent_audit.json').read_text())['status']=='PASS'
bindings=json.loads((root/'data/metadata/LR118_preregistration.json').read_text())['bindings']
bindings.update(json.loads((root/'results/LR118/v1/evidence_freeze.json').read_text())['source_bindings'])
paths=[p.relative_to(root).as_posix() for p in (root/'literature/notes/LR118').glob('*.json')]
note='LR118 named1912edition trace:twofixedpublicarchivequeries both empty, zeroopens/downloads/views. Edition/rule/delivery NOT_READY; no absence or language claim. Twoanchors/frozenbindings independently checked. Further same-edition searches deferred absent new lead; scopeCLOSED.'
print(seal('LR118','reports/LR118_MENTZ_PUBLIC_ARCHIVE_TRACE_REPORT.md',note,paths,
           'Two exact public-archive queries only; no source-body admission or historical-rule test',bindings))
