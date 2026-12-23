from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
out=Path('results/E717/v2');paper=Path('papers/boundary_prediction/v0.2')
dump(out/'visual_review.json',dict(utc=datetime.now(timezone.utc).isoformat(),inspected=True,paths={p.as_posix():sha(p) for p in [paper/'inventory_and_information_v1.png',paper/'inventory_and_information_v2.png']},original_issue='v1 internal legends overlap right-side points',v2_findings='Shared legend outside panels; all marks, 8 labels, units, zero baselines and limitation footer visible; no clipping/overlap observed.',final_figure=(paper/'inventory_and_information_v2.png').as_posix(),point_changes=False,visual_judgment_not_formal_proof=True))
paths=[p.as_posix() for root in ['results/E717/v1','results/E717/v2','papers/boundary_prediction/v0.2','papers/boundary_prediction/v0.2_build_v1_failed'] for p in Path(root).rglob('*') if p.is_file()]
paths+=['tools/refine_E717_figure_v2.py','tools/qualify_E717_visual_and_freeze.py']
dest=Path('data/metadata/E717_output_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in sorted(paths)}))
