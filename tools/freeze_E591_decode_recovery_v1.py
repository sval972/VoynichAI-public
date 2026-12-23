from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E591_decode_recovery_v1_preregistration.json')['bindings']);check_guard('E591_SAVED_JPEG_DECODE_RECOVERY_V1');target=Path('data/metadata/E591_decode_recovery_v1_output_freeze.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E591/decode_recovery_v1').rglob('*') if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_recovery_preview_audit_or_manual_views=True,bindings={s:sha(s) for s in paths}))
