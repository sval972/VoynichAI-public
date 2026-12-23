from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
reg=load('data/metadata/E348_preregistration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
inventory=load('data/metadata/E348_physical_inventory_v1.json')
assert inventory['status']=='physical_support_incomplete' and inventory['complete_glyph_slot_count'] is None and inventory['no_fit_or_score_or_mapping_computed']
assert len(inventory['proposed_seven_gap_groups_not_certified_lexical_words'])==7
paths=['data/metadata/E348_preregistration.json','data/metadata/E348_physical_inventory_v1.json','experiments/E348_physical_support_failure_note.md','results/E348/inspection/crop_receipt.json','results/E348/inspection/fixed_first_row_region.png','tools/freeze_E348_partial_inventory.py']
out=Path('data/metadata/E348_inventory_freeze_v1.json'); assert not out.exists()
dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_mapping_arithmetic=True,physical_support_FAIL=True,not_zero_consistent_maps=True,no_partition_repair_or_source_replacement=True))
registration_commit('E348_inventory_v1',paths+[out.as_posix()],'Preserve incomplete historical physical unit inventory before any mapping arithmetic')
print('E348 physical support failure and partial inventory frozen; mapping not run')
