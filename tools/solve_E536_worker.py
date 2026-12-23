from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E534_independent_relation_join import join
identity=sys.argv[1];o=Path('results/E536/v1');r=load(o/f'{identity}_solver_input.json')
assert r['identity']==identity
result=join(r['queries'],r['dictionary'],r['state_cap'],r['attempt_cap'],r['seconds'])
if result['status']=='COMPLETE' and len(result['keys'])>256:
    result=dict(status='CENSORED_KEY_OUTPUT_BOUND',completed_count=len(result['keys']),keys=None,not_zero_or_unique=True)
dump(o/f'{identity}_raw_result.json',result)
