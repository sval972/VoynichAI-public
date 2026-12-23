from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E585_larger_known_design import build
p=load('data/metadata/E585_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E585/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromNames(['tests.test_larger_known_design','tests.test_exact_decision_consensus']);test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==18
rows=load('results/E577/v1/literal_training_rows.json');prefix=load('results/E577/v1/prospective_candidate.json')['candidate']['selected_rows'];pack=build(rows,rows[30]['literal_word'],[r['index'] for r in prefix]);pack['unicode_version']=unicodedata.unidata_version;dump(out/'models.json',pack.pop('models'));dump(out/'queries.json',pack.pop('queries'));dump(out/'audit_truth.json',pack.pop('audit_truth'));dump(out/'selection.json',pack);target=Path('data/metadata/E585_input_freeze.json');assert not target.exists();paths=[s.as_posix() for s in out.iterdir() if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_either_engine=True,bindings={s:sha(s) for s in paths},queries=len(load(out/'queries.json')),models=8,truth_not_used_for_inference=True));print(dict(models=8,queries=len(load(out/'queries.json')),active_units=len(pack['unit_labels']),synthetic_unused_slots=pack['synthetic_unused_slots']))
