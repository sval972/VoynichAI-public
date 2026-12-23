from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
reg=load('data/metadata/E354_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
path='data/metadata/E354_keyed_physical_observations_v1.json';o=load(path)
assert o['source_crop_sha256']==sha(o['source_crop']) and len(o['groups'])==7
assert [g['raw_box'] for g in o['groups']]==reg['fixed_group_boxes'] and [g['position'] for g in o['groups']]==list(range(1,8))
assert o['crop_views']==1 and o['cached_key_page_views']==0 and o['no_word_compatibility_computed_before_freeze']
key=set(load(o['key_source'])['printed_labels_left_to_right']);assert all(set(g['supported_key_motif_labels'])<=key for g in o['groups'])
paths=[path,'data/metadata/E354_preregistration.json','tools/freeze_E354_keyed_physical_observations.py'];out=Path('data/metadata/E354_physical_observation_freeze.json');assert not out.exists()
dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_grading_or_word_comparison=True,primed_not_independent=True))
registration_commit('E354obs',paths+[out.as_posix()],'Freeze complete seven-group partial physical ledger before historical transfer grading')
print('E354 keyed physical observations frozen')
