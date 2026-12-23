"""Freeze finite physical scope and necessary controls before original request."""
import sys,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1146_io import reg,sha,save
x=reg();assert not (R/'results/E1146').exists();tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_physical_wrap_feasibility.py'));assert tests.wasSuccessful();ps=['src/statistics/physical_wrap_feasibility.py','tools/E1146_io.py','tools/acquire_E1146.py','tools/E1146_pixels.py','tools/audit_E1146.py','tools/freeze_E1146.py','tests/test_physical_wrap_feasibility.py'];save('data/metadata/E1146_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_request_pixels=True,scientific_checks=tests.testsRun,bindings={p:sha(p) for p in ps}));print('E1146sixchecks/freezePASS; sourcepixelsnotread',flush=True)
