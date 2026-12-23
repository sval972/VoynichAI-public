from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E579_evidence_ladder_inputs import evidence_inputs
p=load('data/metadata/E579_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E579/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_evidence_ladder_inputs'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==8
words=load('results/E578/v1/selection.json')['unit_words'];old=load('results/E578/v1/audit_truth.json');pack=evidence_inputs(words,[('UNIQUE_SUFFIX',old[0]['actual_key']),('AMBIGUOUS_CODE',old[2]['actual_key'])]);dump(out/'solver_inputs.json',pack['solver_inputs']);dump(out/'audit_truth.json',pack['audit_truth']);target=Path('data/metadata/E579_input_freeze.json');assert not target.exists();paths=[s.as_posix() for s in out.iterdir() if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_evidence_inference=True,bindings={s:sha(s) for s in paths},truth_not_solver_input=True));print(dict(prepared=6))
