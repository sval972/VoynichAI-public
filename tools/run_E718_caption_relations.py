from pathlib import Path
from datetime import datetime,timezone
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.documentary_relation_graph import relation_summary
from tests.test_documentary_relation_graph import DocumentaryGraphTests
start=time.perf_counter()
for p in ['E718_preregistration','E718_annotation_freeze','E718_code_freeze']:verify_bindings(load('data/metadata/'+p+'.json')['bindings'])
suite=unittest.defaultTestLoader.loadTestsFromTestCase(DocumentaryGraphTests);result=unittest.TextTestRunner(verbosity=2).run(suite);assert result.wasSuccessful()
out=Path('results/E718/v1');dest=out/'summary.json';assert not dest.exists()
dump(dest,relation_summary(load(out/'annotation.json')))
reg=load('data/metadata/E718_preregistration.json');assert time.perf_counter()-start<reg['phase_seconds']
dump(out/'run_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,fixtures=result.testsRun,seconds=time.perf_counter()-start,network_requests=0,image_views=0,native_text=False))
print(load(dest))
