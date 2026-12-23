from pathlib import Path
from datetime import datetime,timezone
import sys,unittest,importlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E355_preregistration.json');sealed=load('results/E355/report_artifact_manifest.json');source='tests/test_E355_reference_comparison.py';module='tools/E355_reference_comparison.py'
assert sha(module)==sealed['hashes'][module] and source not in reg['bindings'] and source not in sealed['hashes']
suite=unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('tests.test_E355_reference_comparison'));r=unittest.TextTestRunner().run(suite);assert r.wasSuccessful() and r.testsRun==9
dump(Path('results/E364/ancillary_E355_current_fixture_validation.json'),dict(status='pass',utc=datetime.now(timezone.utc).isoformat(),tests=9,current_fixture_source_sha256=sha(source),sealed_comparison_module_sha256=sha(module),original_fixture_version_binding_absent=True,not_retroactive_preregistration_repair=True,no_historical_or_native_data_processed=True))
print('Current E355 fixture source: nine synthetic checks pass; original pinning gap retained')
