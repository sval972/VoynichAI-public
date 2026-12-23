from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E686_visual_input_freeze_v3.json')['bindings']);manifest=load('results/E686/v1/VIEWS_V2/manifest_v3.json');ledger=load('results/E686/v1/observer_caption_ledger.json');assert len(manifest['views'])==5 and len(ledger['plant_drawing_groups'])==8 and len(ledger['caption_candidates'])==17 and not any(c['complete'] for c in ledger['caption_candidates']) and ledger['selected_caption_for_lookup'] is None
views=[dict(order=v['order'],path=v['path'],sha256=v['sha256'],observation_method='view_image once; wholeleaf high then four original-detail fixed tiles',single_primed_observer=True) for v in manifest['views']]
dump(Path('results/E686/v1/visual_exposure_receipt.json'),dict(utc=datetime.now(timezone.utc).isoformat(),folio='LJS62 1r',wholeleaf_views=1,fixed_quadrant_views=4,additional_views=0,views=views,native_manuscript_pixels=0,reduced_TIFF_frame_viewed=False,external_plant_lookup_before_freeze=False))
paths=['results/E686/v1/observer_caption_ledger.json','results/E686/v1/visual_exposure_receipt.json','tools/freeze_E686_observer_ledger.py'];dest=Path('data/metadata/E686_observer_ledger_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_external_plant_lookup=True,caption_lookup_selection=None,fixed_leaf_view_budget_closed=True))
