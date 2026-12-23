from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.end_rewrite_forecast import features
from tests.test_end_rewrite_forecast import EndRewriteForecastTests
start=time.perf_counter()
for n in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E725_'+n+'.json')['bindings'])
out=Path('results/E725/v1');assert not out.exists();out.mkdir(parents=True)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(EndRewriteForecastTests);tested=unittest.TextTestRunner(verbosity=2).run(suite);assert tested.wasSuccessful()
with gzip.open('results/E723/v1/outer_token_pairs.jsonl.gz','rt',encoding='utf8') as f:pairs=[json.loads(line) for line in f]
table=features(pairs);assert len(table)==356 and sum(r['changed'] for r in table)==32 and len({r['group_id'] for r in table})==6
dump(out/'feature_target_table.json',table)
dump(out/'feature_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),fixtures=tested.testsRun,targets=356,changed=32,groups=6,no_natural_fit_yet=True,input_only_neighbor_contexts=True,seconds=time.perf_counter()-start))
paths=[(out/'feature_target_table.json').as_posix(),(out/'feature_receipt.json').as_posix()]
dest=Path('data/metadata/E725_features_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),before_natural_fitting=True,bindings={p:sha(p) for p in paths}))
print(load(out/'feature_receipt.json'))
