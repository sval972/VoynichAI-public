from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E628_preregistration.json')['bindings']);mode=sys.argv[1]
if mode=='input':
    check_guard('E628_CONTROL_TABLE_ONLY_PREPARATION');assert load('results/E628/v1/preparation.json')['status']=='READY';paths=['results/E628/v1/'+x for x in ['table_only_inputs.jsonl.gz','fixtures.txt','preparation.json']]
else:
    assert mode=='output';verify_bindings(load('data/metadata/E628_input_freeze.json')['bindings']);check_guard('E628_BLIND_CONTROL_BITSET_REPLAY');assert load('results/E628/v1/summary.json')['status']=='COMPLETE_EXECUTION';paths=[x.as_posix() for x in Path('results/E628/v1').rglob('*') if x.is_file()]
p=Path('data/metadata/E628_'+mode+'_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_search_or_independent_audit=True,bindings={x:sha(x) for x in paths}))
