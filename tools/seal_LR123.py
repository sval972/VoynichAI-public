from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((root/'results/LR123/v1/independent_audit.json').read_text());assert a['status']=='PASS'
g=json.loads((root/'logs/storage_resume_2026_10_03/LR123_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
b=json.loads((root/'data/metadata/LR123_preregistration.json').read_text())['bindings']
b.update(json.loads((root/'results/LR123/v1/evidence_freeze.json').read_text())['source_bindings'])
paths=list(b2 for b2 in b if b2.startswith('literature/notes/LR123/'))
note='LR123 broader cited-book inventory CLOSED:2queries/7opens/1find admit Wattenbach1875second-edition Google/OpenLibrary metadata569pages and literal unvisited IAitem/PDF pointers; no bytes/rules. Johnen1911primary opens cachemiss, pointers only.23bindings/17notes/18anchors auditPASS, threeguards clean. Garbled page grouping corrected before queries and remainsUNKNOWN; no native/protected body or loan/account action.'
print(seal('LR123','reports/LR123_CITED_BOOK_CATALOGUE_INVENTORY_REPORT.md',note,paths,'Primary bibliography metadata and literal unvisited leads for exact editions; source bytes/rules/availability not admitted',b))
