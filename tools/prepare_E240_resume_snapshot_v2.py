from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E240/v1');a=load('data/metadata/E240_execution_amendment_v2.json')
for p,h in {**a['code'],**a['inputs'],a['protocol']:a['sha256']}.items():assert sha(p)==h
assert not (O/'resume_snapshot_v2.json').exists() and not (O/'execution.json').exists() and (O/'incomplete.json').exists();g=load('logs/storage_resume_2026_10_03/E240_three_cycle_neighborhood_v1_guard.json');assert g['worker_returncode']==2 and g['stop_reason'] is None and not g['storage_events'],g
paths=[p.as_posix() for p in O.rglob('*') if p.is_file()]+['logs/storage_resume_2026_10_03/E240_three_cycle_neighborhood_v1_guard.json','logs/storage_resume_2026_10_03/E240_three_cycle_neighborhood_v1.log'];dump(O/'resume_snapshot_v2.json',dict(hashes={p:sha(p) for p in paths},original_cap_failure_preserved=True,scientific_choices_unchanged=True));print(dict(snapshot_files=len(paths),cap=load(O/'incomplete.json')))
