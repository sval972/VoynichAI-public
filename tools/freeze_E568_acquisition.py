from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E568_acquisition_binding.json')['bindings']);check_guard('E568_TWO_RAW_FILES_CHECKPOINTED_ACQUISITION');summary=load('results/E568/acquisition_summary.json');assert summary['status']=='BOTH_COMPLETE';paths=['results/E568/acquisition_summary.json']+[s.as_posix() for s in Path('results/E568/acquisition').rglob('*') if s.is_file()]
for row in summary['rows']:
    manifest=load(row['manifest']);paths+=[manifest['raw_path']]+[r['raw_path'] for r in manifest['chunks']]
t=Path('data/metadata/E568_acquisition_output_freeze.json');assert not t.exists();dump(t,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_byte_audit_or_new_pixels=True,bindings={s:sha(s) for s in paths}))
