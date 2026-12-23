from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/LR140/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_DELEGATED_PORTAL_RECORDS' and a['checked_bindings']==33 and a['managed_calls']==1 and a['child_actions']==0 and a['anchors']==4
assert a['gates']['P1']=='NOT_READY_GENERIC_JAVASCRIPT_SHELL_ONLY'
g=read('logs/storage_resume_2026_10_03/LR140_final_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/LR140_{name}.json')['bindings'])
b.update(read('results/LR140/v1/evidence_freeze.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR140').glob('*.json')]
note='LR140 CLOSED:delegatedTecaHTTPSroothypothesisonemanagedopen/genericCONTENTdmJavaScriptshell/3lines/noBMLcollectionidentityorlinks. P1/P2NOT_READY,nochildeverclicked/noassets/scripts/object. Actual46-linkLR139regression+12parser/32target/19link/stopcontrols;33bindingseparateauditPASS/fouranchors/guards clean. LR139partialunchanged;notcollectionabsence/noqueryorURLguess. Nextofficialpublicmetadatadocumentationrequiresnewregistration;fullencoderNOT_READY/nativeholdoutsclosed.'
print(seal('LR140','reports/LR140_DELEGATED_TECA_PORTAL_REPORT.md',note,paths,'Bounded delegated portal shell stop; qualified displayed-host instrument, no collection or witness identity admitted',b))
