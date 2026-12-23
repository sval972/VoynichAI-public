from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
assert load('data/metadata/LR057_preregistration.json')['period_bounds']==[1250,1650]
paths=['experiments/LR057_DATE_SCREEN_CLARIFICATION_V2.md',
 'tools/freeze_LR057_date_screen_clarification.py','data/metadata/LR057_preregistration.json']
p=Path('data/metadata/LR057_date_screen_clarification_v2.json');assert not p.exists()
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},
 date_list_already_seen=True,detail_pages_opened=0,source_pixel_views=0,
 selection_first_wholly_eligible_date_leads_in_original_order=True,unchanged_admission_gates=True,
 interpreted_detail_record_budget_not_new_query_or_date_window=True))
registration_commit('LR057_DATE_SCREEN_V2',paths+[p.as_posix()],
 'Clarify whole-date screening after overlapping catalog filter and before detail source selection')
