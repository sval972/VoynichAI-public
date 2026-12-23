from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','recursive_v3_output_freeze','geometry_output_freeze']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
paths=['data/metadata/E676_table_cell_annotations.json','tools/freeze_E676_cell_annotations.py'];p=Path('data/metadata/E676_cell_annotations_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},after_source_guided_whole_page_review_before_code_value_join=True,no_answer_comparison_or_cross_font_identity_adopted=True))
