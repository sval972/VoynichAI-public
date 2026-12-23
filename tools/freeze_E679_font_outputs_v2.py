from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E679_source_code_v2_freeze.json')['bindings']);stage=sys.argv[1]
if stage=='unit_output':check_guard('E679_SOURCE_FONT_PROGRAM_FRAMING_V2');folder=Path('results/E679/v1/FONTS_V2')
elif stage=='comparison_output':verify_bindings(load('data/metadata/E679_unit_output_v2_freeze.json')['bindings']);check_guard('E679_CROSS_FONT_EXACT_COMPARISON_V2');folder=Path('results/E679/v1/COMPARISON_V2')
else:raise ValueError(stage)
paths=[p.as_posix() for p in folder.iterdir() if p.is_file()]+['tools/freeze_E679_font_outputs_v2.py'];p=Path('data/metadata/E679_'+stage+'_v2_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},source_only_no_key_extension=True,original_failure_preserved=True))
