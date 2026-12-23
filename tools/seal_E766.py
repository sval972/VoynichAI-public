from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((root/'results/E766/v1/independent_audit.json').read_text());assert a['status']=='PASS'
g=json.loads((root/'logs/storage_resume_2026_10_03/E766_final_audit_v1_guard.json').read_text())
assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['E766_preregistration.json','E766_code_freeze.json','E766_visual_freeze.json']:
    b.update(json.loads((root/'data/metadata'/name).read_text())['bindings'])
note='E766 CLOSED: five fixed unread Mentz1931context pages/18observations distinguish lexical and mnemonic arrangements, proposed historical stages and Greek comparison; no exact Roman edition locator or full encoder. P0scopedmechanicalPASS/P1coveragePASS/P2P3NOT_READY. Independent pre-view geometry and final auditPASS; two import/runtime failures preserved, original checker unchanged, zero storageevents/no new network/native/protected body. Greek1929citation is a separate unadmitted source lead.'
print(seal('E766','reports/E766_MENTZ_TABLE_CONTEXT_READING_REPORT.md',note,[],
    'Five documentary context views with qualified render geometry; incomplete Roman locator/rules and separate Greek citation',b))
