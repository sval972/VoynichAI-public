from pathlib import Path
import sys,json,gzip,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E370_source_neighbors import inventory,predictions
reg=load('data/metadata/E370_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
tested=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests',pattern='test_E370_source_neighbors.py'));assert tested.wasSuccessful() and tested.testsRun==8
R=Path('results/E370/v1');assert not R.exists();R.mkdir(parents=True)
with gzip.open(reg['TRAIN_ledger'],'rt',encoding='utf-8') as f:rows=[json.loads(line) for line in f]
records=inventory(rows,reg['target_numbers']);dump(R/'source_neighbors.json',records);dump(R/'source_predictions.json',predictions(records));dump(R/'fixtures.json',dict(tests=8,failures=0,errors=0))
print(dict(records=len(records),predictions=predictions(records)))
