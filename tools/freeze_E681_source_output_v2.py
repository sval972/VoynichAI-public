from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E681_source_code_v2_freeze.json')['bindings']);check_guard('E681_SOURCE_PAINT_STATE_TRACE_V2');paths=[p.as_posix() for p in Path('results/E681/v1/SOURCE_V2').iterdir() if p.is_file()]+['tools/freeze_E681_source_output_v2.py'];p=Path('data/metadata/E681_source_output_v2_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_audit=True,unembedded_font_bounds_stay_unqualified=True))
