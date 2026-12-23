from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/E771/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['P1']==a['P2']=='NOT_READY' and a['HTTP_status'] is None and a['retained_bytes']==0
for tag in ['implementation','final_audit']:
    g=json.loads((R/f'logs/storage_resume_2026_10_03/E771_{tag}_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for n in ['preregistration','code_freeze']:b.update(json.loads((R/f'data/metadata/E771_{n}.json').read_text())['bindings'])
note='E771 CLOSED:one exactCNTCDN localGETattempt PermissionError13/Win10013 socketforbidden beforeHTTP/nullstatus/0bytes. P1P2NOT_READY, no source/containerparse; not source availability or origin status. Reused unchanged13gatecontrols/namespace-only orchestration,22binding independent auditPASS/guards clean, childterminal. No retry/redirect/view/native/protected body; separate environment-permission test requires new registration.'
print(seal('E771','reports/E771_EXACT_CNT_BW_ENTITY_REPORT.md',note,[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E771').rglob('*') if p.is_file()],
    'Failed local socket before HTTP, source unavailable UNKNOWN, no entity/container/rules',b))
