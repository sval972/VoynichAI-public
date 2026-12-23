from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/E775/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['checked_bindings']==39 and a['view_attempts']==13 and a['observations']==28 and a['located_table_pages']==4
g=json.loads((R/'logs/storage_resume_2026_10_03/E775_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for n in ['preregistration','code_freeze','visual_freeze']:b.update(json.loads((R/f'data/metadata/E775_{n}.json').read_text())['bindings'])
note='E775 exploratory CLOSED:13fixed newviews/28observations locate PDF125/127/129/131asTab1/2/3/4; index114–117andfiveapparentlyblankpages, no globalformula/collation. P1scopePASS/P2table-location-onlyPASS/P3exactmapping-only; no fulltranscription/encoder.39binding separate auditPASS/guards clean. Currentindex/tableveritates2,60vspriorobserverparaphraseveritatis60UNRESOLVED, no oldprimaryre-view/errorattribution.39distinctCNTpages exposed,392vs394unresolved; no native/protected/network/oldgate repair.'
print(seal('E775','reports/E775_CNT_FIXED_TABLE_TRANSITION_REPORT.md',note,[],
    'Fixed developmental table-layout mapping only with unresolved prior-summary label discrepancy; not a reliable complete glyph corpus or encoder',b))
