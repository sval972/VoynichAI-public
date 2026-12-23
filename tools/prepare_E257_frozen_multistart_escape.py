from pathlib import Path
from datetime import datetime,timezone
import sys,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
from tools.E257_common_start_helpers import starts
O=Path('results/E257/v1');reg=load('data/metadata/E257_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'common_new_starts.json').exists();requests=load('results/E249/v1/requests.json');subset=[requests[i] for i in reg['request_indices']];old=[load(f'results/E249/v1/searches/{i:02d}.json')['result']['candidate_models']['EN']['initial_keys'] for i in reg['request_indices']];common=starts(23,32,reg['namespace']);dump(O/'requests.json',subset);dump(O/'old_starts.json',old);dump(O/'common_new_starts.json',common);p=Path('data/metadata/E257_actual_starts_freeze.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),python_version=platform.python_version(),namespace=reg['namespace'],common_starts_sha256=sha(O/'common_new_starts.json'),old_starts_sha256=sha(O/'old_starts.json'),requests_sha256=sha(O/'requests.json'),before_any_new_search_trial=True,generator_no_truth_or_bookcontent_input=True,random_trials=64,old_replays=8));registration_commit('E257_starts',[(O/x).as_posix() for x in ('requests.json','old_starts.json','common_new_starts.json')]+[p.as_posix()],'Freeze source-free common starts before key escape trials');print(dict(status='actual_starts_frozen'))
