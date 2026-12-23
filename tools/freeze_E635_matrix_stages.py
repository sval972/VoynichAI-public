from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','matrix_code_freeze']:verify_bindings(load('data/metadata/E635_'+n+'.json')['bindings'])
mode=sys.argv[1]
if mode=='input':
    check_guard('E635_FAST_MATRIX_READINESS');assert load('results/E635/v1/MATRIX/readiness.json')['status']=='READY';paths=['results/E635/v1/MATRIX/'+x for x in ['fixtures.stderr.txt','readiness.json','runtime_provenance_preparation.json']]+['results/E635/v1/QUAL/independent_finite_table_full_key_audit.json','results/E634/v1/cases_without_answers.jsonl.gz','results/E634/v1/classes_without_answers.jsonl.gz','data/metadata/E634_input_freeze.json']
else:
    assert mode=='output';verify_bindings(load('data/metadata/E635_matrix_input_freeze.json')['bindings']);check_guard('E635_FRESH_FAST_BOOLEAN_MATRIX');assert load('results/E635/v1/MATRIX/summary.json')['status'] in ['COMPLETE_EXECUTION','CONTROL_GATE_NOT_MET','TIME_OR_STOP_CENSORED'];paths=[x.as_posix() for x in Path('results/E635/v1/MATRIX').rglob('*') if x.is_file()]
p=Path('data/metadata/E635_matrix_'+mode+'_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_fresh_matrix_or_independent_core_audit=True,bindings={x:sha(x) for x in paths}))
