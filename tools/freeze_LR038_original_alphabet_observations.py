from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
o=load('data/metadata/LR038_original_alphabet_observations_v1.json');r=load('literature/raw/LR038/image_request1.json')
assert o['source_sha256']==r['sha256']==sha(o['source_path']) and o['source_size']==r['size']
assert o['whole_page_views']==1 and o['crops_rotations_enhancements_OCR']==0
assert o['printed_labels_left_to_right']==[x['label'] for x in o['geometry_inventory_analytic_not_fitted_decoder']]
assert len(set(o['printed_labels_left_to_right']))==23
paths=['data/metadata/LR038_original_alphabet_observations_v1.json','data/metadata/LR038_selected_article_page_freeze.json','literature/raw/LR038/image_request1.json',o['source_path'],'tools/freeze_LR038_original_alphabet_observations.py']
out=Path('data/metadata/LR038_original_alphabet_observation_freeze.json');assert not out.exists()
dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},single_primed_observer=True,before_Munich_correspondence_test=True,not_blind_decipherment=True))
registration_commit('LR038obs',paths+[out.as_posix()],'Freeze inspected original alphabet geometry and abbreviation uncertainty before transfer test')
print('LR038 original alphabet observations frozen')
