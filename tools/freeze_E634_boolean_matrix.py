from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E634_preregistration.json')['bindings']);mode=sys.argv[1]
if mode=='input':
    check_guard('E634_BOOLEAN_REPLAY_PREPARATION');assert load('results/E634/v1/preparation.json')['status']=='READY';paths=['results/E634/v1/'+x for x in ['fixtures.txt','preparation.json','cases_without_answers.jsonl.gz','classes_without_answers.jsonl.gz']]
else:
    assert mode=='output';verify_bindings(load('data/metadata/E634_input_freeze.json')['bindings']);check_guard('E634_FRESH_BOOLEAN_MATRIX');assert load('results/E634/v1/summary.json')['status'] in ['COMPLETE_EXECUTION','CONTROL_GATE_NOT_MET','TIME_OR_STOP_CENSORED'];paths=[x.as_posix() for x in Path('results/E634/v1').rglob('*') if x.is_file()]
p=Path('data/metadata/E634_'+mode+'_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_search_or_independent_audit=True,bindings={x:sha(x) for x in paths}))
