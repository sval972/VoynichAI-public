from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E589_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E589/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_complete_decision_domains'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==8;models=[];queries=[]
for row in load('results/E581/v1/models.json'):
    pack=load(row['input_path']);name='KNOWN_'+row['model_name'];models.append(dict(model_name=name,population='KNOWN',source_model=row['model_name'],spec=pack['model']))
    for q in pack['queries']:queries.append(dict(query_id=len(queries),model_name=name,population='KNOWN',source_query_id=q['query_id'],kind=q['kind'],constraints=q['constraints']))
for spec in load('results/E585/v1/models.json'):models.append(dict(model_name='LARGER_'+spec['model_name'],population='LARGER',source_model=spec['model_name'],spec=spec))
for q in load('results/E585/v1/queries.json'):queries.append(dict(query_id=len(queries),model_name='LARGER_'+q['model_name'],population='LARGER',source_query_id=q['query_id'],kind=q['kind'],constraints=q['constraints'],indices=q['indices']))
assert len(models)==22 and len(queries)==14708;dump(out/'models.json',models);dump(out/'queries.json',queries);target=Path('data/metadata/E589_input_freeze.json');assert not target.exists();paths=[s.as_posix() for s in out.iterdir() if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_partial_support_known_transfer=True,bindings={s:sha(s) for s in paths},models=22,queries=14708,no_truth_or_prior_statuses_in_inputs=True));print(dict(prepared=14708,models=22))
