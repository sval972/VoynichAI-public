from pathlib import Path
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','output_freeze','audit_method_freeze','deep_stress_amendment']:verify_bindings(load('data/metadata/E640_'+n+'.json')['bindings'])
out=Path('results/E640/v1/DEEP_STRESS');out.mkdir(exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E640_deep_refutations'));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==4;dump(out/'summary.json',dict(status='pass_deep_sourcefree_chain_positive_censor_and_mutation',fixtures=4,large_odd_cycles=6,even_positive_cycles=2,deep_censor=1,deep_mutation=1,original_engine_and_verifier_unchanged=True,no_real_tables=True))
