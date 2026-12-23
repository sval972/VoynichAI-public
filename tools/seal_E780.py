from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/E780/v1/closure_v2.json');assert a['status']=='CLOSED_PREPARATION_NOT_READY' and a['actual_catalogue_queries']==0
g=read('logs/storage_resume_2026_10_03/E780_close_v2_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','phaseA_code_freeze','phaseA_amendment_v2','form_code_freeze_v2']:b.update(read(f'data/metadata/E780_{name}.json')['bindings'])
paths=[p.relative_to(R).as_posix() for base in ['literature/notes/E780','literature/raw/E780'] for p in (R/base).rglob('*') if p.is_file()]
note='E780 CLOSED preparationNOT_READY/PhaseBNOT_EXECUTED:1managedopen+1registeredrawHTMLGET,242014bytes, frozenexplicitaction/optionvaluegatefails.7plan/13formcontrolsPASS;26bindingseparateaudit reproducesnegative, no gate repair.0catalogue/item/PDF/image/native/protectedbody. Source-informed endpoint hypothesis needs separate prospective test.'
print(seal('E780','reports/E780_HERMES_CATALOGUE_METADATA_REPORT.md',note,paths,'Official query-form preparation only, frozen gate failed; no actual catalogue data',b))
