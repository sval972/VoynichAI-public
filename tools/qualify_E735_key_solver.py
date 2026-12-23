from pathlib import Path
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tests.test_unknown_key_junction import TestUnknownKeyJunction
verify_bindings(load('data/metadata/E735_code_freeze.json')['bindings'])
p=Path('results/E735/v1/scientific_tests.json');assert not p.exists();s=io.StringIO();r=unittest.TextTestRunner(stream=s,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestUnknownKeyJunction));dump(p,dict(all_complete=r.wasSuccessful(),tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),output=s.getvalue()));print(dict(tests=r.testsRun,all_complete=r.wasSuccessful()));assert r.wasSuccessful(),s.getvalue()
