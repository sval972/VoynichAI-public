from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha,load
O=Path('results/E200/v1');assert load(O/'validation.json')['status']=='pass';p=O/'visual_qa.json';assert not p.exists();dump(p,dict(status='pass',reviewed_utc=datetime.now(timezone.utc).isoformat(),figure='papers/language_fingerprints/v0.3/figures/recovered_source_and_allography.png',figure_sha256=sha('papers/language_fingerprints/v0.3/figures/recovered_source_and_allography.png'),method='Native local image inspected at rendered2100x780/display2048x761',bars_visible=21,axes_and_group_labels_readable=True,legend_clear=True,no_clipped_or_overlapping_labels=True,query_role_difference_explicit=True,all_source_denominators388=True,qualitative_layout_review_not_independent_scientific_evidence=True));print('Visual QA recorded')
