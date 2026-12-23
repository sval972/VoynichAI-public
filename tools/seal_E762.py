from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((root/'results/E762/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['P1']=='PASS' and a['P3']=='PASS_EXPECTED_REFUSALS'
g=json.loads((root/'logs/storage_resume_2026_10_03/E762_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
b={}
for name in ['E762_preregistration.json','E762_code_freeze.json']:b.update(json.loads((root/'data/metadata'/name).read_text())['bindings'])
paths=['src/corpus/photometric_split.py','tests/test_photometric_split.py','tools/photometric_split_oracle.py']
note='E762 printed photometric controls CLOSED: adaptive gates25/25PASS, fixed12820/25 (all5faint fail), fiveconstants abstain, five larger-neighbor intended-reference gatesFAIL as expected.12fixtures/4096exactarrays and independent35case/55measurement/95component/525054membership/2362500Lsample auditPASS; threeguards clean. No native rerun/transfer, historical unit or translation; E758 remains closed.'
print(seal('E762','reports/E762_PHOTOMETRIC_COMPONENT_CONTROL_REPORT.md',note,paths,'Supplied printed-control contrast qualification plus expected reference-ownership failure; no native/general handwriting readiness',b))
