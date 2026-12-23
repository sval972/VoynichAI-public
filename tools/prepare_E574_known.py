from pathlib import Path
from datetime import datetime,timezone
import sys,itertools,unittest,io,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E574_independent_word_relations import infer_relations
from tools.E574_known_hidden_builder import build
p=load('data/metadata/E574_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E574/v1');out.mkdir(parents=True,exist_ok=False)
stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_known_hidden_boundary_controls'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==8
full=[dict(zip([0,1,2],v)) for v in itertools.permutations(['0','1','00','01','10','11'],3)];expected={r['case_id']:{tuple(map(tuple,k)) for k in r['result']['keys']} for path in load('results/E570/v1/summary.json')['case_batches'] for r in load(path)};qualification=[];started=time.monotonic()
for spec in load('results/E570/v1/matrix_inputs.json'):
    r=infer_relations(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],2,**p['oracle_bounds']);assert r['status']=='COMPLETE';covered={tuple(sorted(k.items())) for k in full if any(all(k[u]==v for u,v in f) for f in r['families'])};assert covered==expected[spec['case_id']];qualification.append(dict(case_id=spec['case_id'],family_count=len(r['families']),attempts=r['attempts'],full_key_count=len(covered)))
dump(out/'oracle_qualification.json',dict(status='PASS',cases=len(qualification),rows=qualification,no_production_inference_import=True,seconds=time.monotonic()-started))
pack=build(load('results/E498/v1/case_0.json')['input']['actual_plaintext']);dump(out/'solver_inputs.json',pack.pop('solver_inputs'));dump(out/'audit_truth.json',pack.pop('audit_truth'));dump(out/'selection.json',pack)
target=Path('data/metadata/E574_input_freeze.json');assert not target.exists();paths=[(out/f).as_posix() for f in ['solver_inputs.json','audit_truth.json','selection.json','oracle_qualification.json','fixtures.stderr.txt']]
dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_known_inference=True,bindings={s:sha(s) for s in paths},known_training_source_only=True,truth_not_solver_input=True));print(dict(prepared=4,inventory=len(pack['unit_labels']),max_codeword_length=len(pack['unit_labels'])-1,qualification_cases=1536))
