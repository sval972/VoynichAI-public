from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
old=Path('tools/run_with_storage_base_guard_v3.py');new=Path('tools/run_with_storage_base_guard_v4.py');assert not new.exists()
s=old.read_text(encoding='utf-8').replace('Actual-base guard v3:','Actual-base guard v4:').replace('tools/storage_guard_runtime_probe_v1.py','tools/storage_guard_runtime_probe_OP002.py');new.write_text(s,encoding='utf-8')
p=Path('data/metadata/OP002_probe_amendment_v2.json');assert not p.exists()
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_new_probes=True,original_probe_selection_failure='Old OP001 probe used immutable OP001 output path and was stop-only; assertion stopped before monitoring test. Original failure/log retained.',guard_v3_sha256=sha(old),guard_v4_sha256=sha(new),new_probe_sha256=sha('tools/storage_guard_runtime_probe_OP002.py'),allowed_changes='guard doc/version and allowed exact probe path only; new unique normal/stop probe artifacts',new_guard_retains_explicit_native_module_and_preflight=True))
print(dict(status='amended'))
