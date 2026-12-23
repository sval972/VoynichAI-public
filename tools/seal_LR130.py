from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/LR130/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['checked_bindings']==10 and a['anchors']==16
g=json.loads((R/'logs/storage_resume_2026_10_03/LR130_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b=json.loads((R/'data/metadata/LR130_preregistration.json').read_text())['bindings'];b.update(json.loads((R/'results/LR130/v1/evidence_freeze.json').read_text())['bindings'])
note='LR130 CLOSED:primary IA CNT Boston copy metadata matches Schmitz1893/LipsiaeTeubneri,394scanpages/132loosetables source fields not verifiedcollation. FirstB/WPDFclick resolves explicitCDN but managed fetch inaccessible/nonretryable; no bookbytes/retry/regularPDF136substitution. P1metadataPASS/P2literalroute-onlyfailedfetch, tenbinding/16anchor auditPASS/guards clean; no GET/view/rules/native/protected body.'
print(seal('LR130','reports/LR130_CNT_PRIMARY_ITEM_REPORT.md',note,[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR130').glob('*.json')],
    'Distinct Boston item metadata and failed literal B/W PDF route, no physical collation/source rules',b))
