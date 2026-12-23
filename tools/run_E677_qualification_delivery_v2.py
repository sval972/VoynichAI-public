from pathlib import Path
from datetime import datetime,timezone
import sys,runpy
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E677_code_freeze.json')['bindings']);g=load('logs/storage_resume_2026_10_03/E677_MANIFEST_QUALIFICATION_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason'];assert not Path('results/E677/v1').exists()
paths=['tools/run_E677_qualification_delivery_v2.py','logs/storage_resume_2026_10_03/E677_MANIFEST_QUALIFICATION_guard.json','logs/storage_resume_2026_10_03/E677_MANIFEST_QUALIFICATION.log'];f=Path('data/metadata/E677_qualification_delivery_v2.json');assert not f.exists();dump(f,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},only_repair='Create missing registered results/E677/v1 parent directory; rerun identical frozen seed/fixtures/code',prior_failure_preserved=True,before_source_comparison=True));Path('results/E677/v1').mkdir(parents=True,exist_ok=False);runpy.run_path('tools/run_E677_qualification.py',run_name='__main__')
