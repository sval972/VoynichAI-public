from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/E777/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['checked_bindings']==35
for tag in ['implementation','manual_01','manual_02','final_audit']:
    g=json.loads((R/f'logs/storage_resume_2026_10_03/E777_{tag}_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for n in ['preregistration','code_freeze','manual_freeze']:b.update(json.loads((R/f'data/metadata/E777_{n}.json').read_text())['bindings'])
note='E777 CLOSED:2explicit unblinded repeatviews/manualfreeze before4selected pypdf/pdfplumber textattempts. Mentzprinted60veritatis;SchmitzTab2printed60veritates/64veritatis, oldobserverparaphrase agreesMentz. Retainedprintedreadings differ,causeUNRESOLVED/nohistoricalerratum.24literal/6syntheticAPIchecks+selection/pathcontrolsPASS;35binding independentimplementationauditPASS/guards clean. SharedembeddedOCRnotindependentwitnesses;no sourceerror/encoder/native/protected/newdistinctpage claim;E776P0partial preserved.'
print(seal('E777','reports/E777_LITERAL_LABEL_ALTERNATE_EXTRACTOR_REPORT.md',note,[], 'Bounded source-local literal record audit, not historical error or native interpretation',b))
