from pathlib import Path
from datetime import datetime,timezone
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
reg=load('data/metadata/E355_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
path='data/metadata/E355_reference_observations_v2.json';o=load(path)
assert o['source_sha256']==sha(o['source']) and [w['original_supplied'] for w in o['words']]==reg['original_supplied_words']
with Image.open(o['source']) as im:assert list(im.size)==o['source_actual_size']==[2383,3642]
assert len(o['words'])==7 and [w['position'] for w in o['words']]==list(range(1,8))
old=load('data/metadata/E355_reference_observations_v1.json');assert o['words']==old['words'] and o['whole_page_views']==1
assert all(1<=len(w['source_candidates'])<=reg['maximum_word_alternatives'] and w['observation'] for w in o['words'])
paths=[path,'data/metadata/E355_reference_observations_v1.json','data/metadata/E355_preregistration.json','tools/freeze_E355_reference_observations.py','tools/freeze_E355_reference_observations_v2.py','tools/repair_E355_observation_geometry_v2.py','logs/E355_unfrozen_geometry_preflight_failure.json'];out=Path('data/metadata/E355_reference_observation_freeze.json');assert not out.exists()
dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_comparison_grading=True,single_primed_observer=True,no_old_input_replacement=True,unfrozen_geometry_v1_failure_preserved=True))
registration_commit('E355obs',paths+[out.as_posix()],'Freeze historical reference readings after typed header-geometry repair, retaining v1 failure')
print('E355 v2 reference observations frozen')
