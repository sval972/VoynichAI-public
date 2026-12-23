from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((root/'results/E761/v1/independent_audit.json').read_text());assert a['status']=='PASS'
g=json.loads((root/'logs/storage_resume_2026_10_03/E761_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
b=json.loads((root/'data/metadata/E761_preregistration.json').read_text())['bindings']
paths=[p.relative_to(root).as_posix() for p in (root/'literature/notes/E761').glob('*.json')]
note='E761 literal Oxford digital routes CLOSED: two predeclared managed opens give inaccessible shortener and Digital.Bodleian timeout; no collection/witness/item/digital metadata. P0 provenance/caps PASS; P1/P2/P3/P4NOT_READY. No retry/thirdroute/images/protected body. Seven bindings and guarded independent audit pass; defer same routes absent new lead.'
print(seal('E761','reports/E761_OXFORD_DIGITAL_COLLECTION_REPORT.md',note,paths,'Two literal public digital collection routes; delivery failures only, not historical or availability absence',b))
