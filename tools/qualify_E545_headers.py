from pathlib import Path
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E545_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E545/qualification');out.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_bounded_tar_headers','tests.test_raster_metadata_gate_v2'],capture_output=True,text=True);(out/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 32 tests' in q.stderr;dump(out/'summary.json',dict(status='pass',fixtures=32,no_actual_source_archive_or_native_pixels=True))
