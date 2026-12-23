from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E562_preregistration.json')['bindings']);check_guard('E562_SINGLE_RAW_OPTICAL_ACQUISITION');m=load('results/E562/source_manifest.json');assert m['status']=='COMPLETE_CONDITIONAL_RANGE_ASSEMBLY_PREFIX_AGREES';paths=[s.as_posix() for s in Path('results/E562').rglob('*') if s.is_file()]+[m['raw_path']]+[r['raw_path'] for r in m['chunks']];t=Path('data/metadata/E562_output_freeze.json');assert not t.exists();dump(t,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_byte_audit=True,bindings={s:sha(s) for s in paths}))
