from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
r=load('data/metadata/E387_memory_deviation.json');verify_bindings(r['bindings']);check_guard('E387_printed_sequences_producer_v1')
p=Path('data/metadata/E387_memory_monitor_freeze.json');assert not p.exists() and not Path('logs/storage_resume_2026_10_03/E387_printed_sequences_independent_v1.log').exists()
files=['tools/monitor_E387_independent_memory.ps1','tools/freeze_E387_memory_monitor.py','data/metadata/E387_memory_deviation.json'];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={f:sha(f) for f in files},independent_ceiling_bytes=r['independent_worker_memory_ceiling_bytes'],actual_pid_identity_preflight=True,sampling_seconds=2,scientific_worker_code_unchanged=True,before_independent_worker=True));print('Independent memory ceiling monitor frozen')
