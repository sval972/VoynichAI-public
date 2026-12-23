from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E613_preregistration.json');verify_bindings(p['bindings'])
for eid in ['E598','E606']:verify_bindings(load('data/metadata/'+eid+'_output_freeze.json')['bindings'])
out=Path('results/E613/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_positive_constraint_extension'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==12;paths=[(out/'fixtures.stderr.txt').as_posix()];target=Path('data/metadata/E613_input_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_extension_matrix=True,bindings={s:sha(s) for s in paths},questions=1119540,fixtures=12,qualified_source_output_manifests_freshly_verified=['E598','E606']));print(dict(fixtures=12,questions=1119540,no_solver_used=True))
