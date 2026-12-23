from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','request_freeze','delivery_v2_freeze','framing_freeze','framing_v2_freeze']:verify_bindings(load('data/metadata/LR080_'+n+'.json')['bindings'])
check_guard('LR080_CONTROL_SOURCE_FRAMING_V2');paths=['tools/freeze_LR080_framing_v2_output.py']+[p.as_posix() for p in Path('results/LR080/v1/FRAMING_V2').iterdir() if p.is_file()];f=Path('data/metadata/LR080_framing_v2_output_freeze.json');assert not f.exists();dump(f,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_visual_consultation_and_artifact_audit=True))
