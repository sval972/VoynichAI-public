from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/E774/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['checked_bindings']==38 and a['view_attempts']==16 and a['observations']==72 and a['P3']=='NOT_READY_OPERATIONAL_WORD_ENCODER'
g=json.loads((R/'logs/storage_resume_2026_10_03/E774_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for n in ['preregistration','code_freeze','visual_freeze']:b.update(json.loads((R/f'data/metadata/E774_{n}.json').read_text())['bindings'])
note='E774 exploratory CLOSED:16fixed newviews/72observations; printed6–20actuallyread(PDF11folioUNKNOWN), no offset. Source compilation/Kgaps suppliedA/descriptionswithoutglyphs/handrevisions/colorreports/defectiveprintfigures explicit. P1scopePASSwithlocaluncertainties/P2policyinventory/P3operationalencoderNOT_READY.38binding separate auditPASS/guards clean,26distinct sourcepages exposed,392vs394unresolved; no source-table image/native/protected body/network/oldgate repair.'
print(seal('E774','reports/E774_CNT_EDITORIAL_CONTEXT_REPORT.md',note,[],
    'Exploratory source-critical context, not diplomatic apparatus corpus or complete operational encoder; independent record checks limited',b))
