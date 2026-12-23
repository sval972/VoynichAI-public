from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((root/'results/LR124/v1/independent_audit.json').read_text());assert a['status']=='PASS'
g=json.loads((root/'logs/storage_resume_2026_10_03/LR124_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
b=json.loads((root/'data/metadata/LR124_preregistration.json').read_text())['bindings'];b.update(json.loads((root/'results/LR124/v1/target_freeze.json').read_text())['source_bindings'])
paths=list(p for p in b if p.startswith('literature/notes/LR124/'))
note='LR124 literal GooglePDF resolution CLOSED:2managedactions identify1875second-edition metadata and exact source-provided PDFURL, but PDFfetch cachemiss; no bytes/content. P0/P1/P2PASS metadata/lead only/P3NOT_READY. Separate audit/guardsPASS; query/signature preserved, validityUNKNOWN, no typed URL/cookie/challenge/native/protected body. First ordinary entity admission would need new registration.'
print(seal('LR124','reports/LR124_GOOGLE_LITERAL_PDF_RESOLUTION_REPORT.md',note,paths,'Managed metadata and exact literal download target, no raw PDF/container/grammar admission',b))
