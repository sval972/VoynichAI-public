from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E576_connected_known_builder import build_connected
p=load('data/metadata/E576_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E576/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_connected_known_builder'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==8
prior=load('results/E574/v1/oracle_qualification.json');assert prior['status']=='PASS' and prior['cases']==1536
truth=load('results/E574/v1/audit_truth.json');codebooks=[('UNIQUE_SUFFIX',truth[0]['actual_key']),('AMBIGUOUS_CODE',truth[2]['actual_key'])]
pack=build_connected(load('results/E498/v1/case_0.json')['input']['actual_plaintext'],codebooks);dump(out/'solver_inputs.json',pack.pop('solver_inputs'));dump(out/'audit_truth.json',pack.pop('audit_truth'));dump(out/'selection.json',pack);dump(out/'prior_qualification_link.json',dict(path='results/E574/v1/oracle_qualification.json',sha256=sha('results/E574/v1/oracle_qualification.json'),no_fresh_sourcefree_replay=True,unchanged_oracle_bound_in_preregistration=True))
target=Path('data/metadata/E576_input_freeze.json');assert not target.exists();paths=[s.as_posix() for s in out.iterdir() if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_known_inference=True,bindings={s:sha(s) for s in paths},truth_not_solver_input=True));print(dict(prepared=4,active_units=len(pack['unit_labels']),fixed_inventory=8,synthetic_unused_slots=pack['synthetic_unused_slots']))
