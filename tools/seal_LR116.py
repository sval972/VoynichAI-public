from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
assert json.loads((root/'results/LR116/v1/independent_audit.json').read_text())['status']=='PASS'
bindings={}
for name in ['LR116_preregistration.json','LR116_code_freeze.json']:
    bindings.update(json.loads((root/'data/metadata'/name).read_text())['bindings'])
paths=[p.relative_to(root).as_posix() for p in (root/'data/raw/external_methods/LR116').rglob('*') if p.is_file()]
note='LR116 exact primary catalogue request stopped at TLS verification:1attempt/0HTTPentities/0sourcebytes/0views. Retained search67 vs Haines57 remains unresolved. No retry/certificate change; frozen hashes, error graph, absence of parser/view artifacts and two clean guards checked. ScopeCLOSED, no linguistic implication.'
print(seal('LR116','reports/LR116_MENTZ_CITATION_DIGIT_REPORT.md',note,paths,
           'Unresolved bibliographic digit discrepancy and preserved local TLS refusal; no primary page observation',bindings))
