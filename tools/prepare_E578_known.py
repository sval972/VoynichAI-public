from pathlib import Path
from datetime import datetime,timezone
import sys,unicodedata,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E578_frozen_candidate_builder import build_candidate
p=load('data/metadata/E578_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E578/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_frozen_candidate_builder'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==8
selected=load('results/E577/v1/prospective_candidate.json');assert selected['status']=='READY';oldtruth=load('results/E574/v1/audit_truth.json');codebooks=[('UNIQUE_SUFFIX',oldtruth[0]['actual_key']),('AMBIGUOUS_CODE',oldtruth[2]['actual_key'])];pack=build_candidate(selected['candidate'],codebooks);pack['unicode_version']=unicodedata.unidata_version;dump(out/'solver_inputs.json',pack.pop('solver_inputs'));dump(out/'audit_truth.json',pack.pop('audit_truth'));dump(out/'selection.json',pack)
target=Path('data/metadata/E578_input_freeze.json');assert not target.exists();paths=[s.as_posix() for s in out.iterdir() if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_known_inference=True,bindings={s:sha(s) for s in paths},truth_not_solver_input=True));print(dict(prepared=4,active_units=8,frozen_candidate_max_units=3))
