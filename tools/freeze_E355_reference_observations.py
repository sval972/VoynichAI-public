from pathlib import Path
from datetime import datetime,timezone
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
reg=load('data/metadata/E355_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
path='data/metadata/E355_reference_observations_v1.json';o=load(path)
assert o['source_sha256']==sha(o['source']) and [w['original_supplied'] for w in o['words']]==reg['original_supplied_words']
with Image.open(o['source']) as im:assert list(im.size)==o['source_actual_size'],(list(im.size),o['source_actual_size'])
assert len(o['words'])==7 and [w['position'] for w in o['words']]==list(range(1,8))
assert all(1<=len(w['source_candidates'])<=reg['maximum_word_alternatives'] and w['observation'] for w in o['words'])
paths=[path,'data/metadata/E355_preregistration.json','tools/freeze_E355_reference_observations.py'];out=Path('data/metadata/E355_reference_observation_freeze.json');assert not out.exists()
dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_comparison_grading=True,single_primed_observer=True,no_old_input_replacement=True))
registration_commit('E355obs',paths+[out.as_posix()],'Freeze seven historical reference readings and uncertainty before exact comparison')
print('E355 reference observations frozen')
