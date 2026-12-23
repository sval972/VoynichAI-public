from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for p in Path('data/metadata').glob('LR086*.json'):
    d=load(p)
    if 'bindings' in d:b.update(d['bindings'])
verify_bindings(b);check_guard('LR086_ACCESS_RETENTION_AUDIT_V2');assert load('results/LR086/retention_validation.json')['all_complete']
paths=[p.as_posix() for p in Path('data/raw/external_herbals/LR086_MediManus').rglob('*') if p.is_file()]
print(seal('LR086','reports/LR086_SCHOLARLY_HTML_ACCESS_REPORT.md','LR086singlemetadatarequest locallysocketblocked10013 beforeHTTPresponse/body; receipt/emptyoutputs preserved,6parserfixturespass. No sourceavailabilityinference/image/nativeuse; closed, separatepermission-correctattempt next.',paths,'Local network access failure and parser fixtures, no HTTP body or scientific negative result',b))
