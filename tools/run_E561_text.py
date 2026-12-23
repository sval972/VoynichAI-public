from pathlib import Path
from datetime import datetime,timezone
import sys,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.bounded_tiff_text_fields import selected_text
p=load('data/metadata/E561_preregistration.json');verify_bindings(p['bindings']);s=unittest.defaultTestLoader.discover('tests',pattern='test_bounded_tiff_text_fields.py');r=unittest.TextTestRunner(verbosity=2).run(s);assert r.wasSuccessful() and r.testsRun==10;out=Path('results/E561/selected_technical_text.json');f=Path('data/metadata/E561_output_freeze.json');assert not out.exists() and not f.exists();dump(out,selected_text(Path(p['source_path']).read_bytes()));dump(f,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit_and_manual_review=True,bindings={out.as_posix():sha(out)}));print(dict(status='frozen',fields=len(load(out)['fields'])))
