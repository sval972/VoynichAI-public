from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/LR077_frame_method_freeze.json')['bindings']);check_guard('LR077_SOURCE_FRAME_INSPECTION')
paths=['results/LR077/v1/source_frame.json','results/LR077/v1/fixtures.txt','data/metadata/LR077_external_medical_candidate.json','tools/freeze_LR077_frame_output.py']
p=Path('data/metadata/LR077_frame_output_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={x:sha(x) for x in paths}))
