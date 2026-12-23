from pathlib import Path
from datetime import datetime,timezone
import sys,time,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.frozen_forecast_attribution import diagnose,summarize
from tests.test_frozen_forecast_attribution import FrozenAttributionTests
start=time.perf_counter();reg=load('data/metadata/E726_preregistration.json')
for n in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E726_'+n+'.json')['bindings'])
out=Path('results/E726/v1');assert not out.exists();out.mkdir(parents=True)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(FrozenAttributionTests);tested=unittest.TextTestRunner(verbosity=2).run(suite);assert tested.wasSuccessful()
features={r['pair_id']:r for r in load('results/E725/v1/feature_target_table.json')};fits={f['held_group']:load(f['fit_path']) for f in load('results/E725/v1/folds.json')}
with gzip.open('results/E725/v1/predictions.jsonl.gz','rt',encoding='utf8') as f:predictions=[json.loads(line) for line in f]
rows=[diagnose(features[p['pair_id']],p,fits[p['held_group']]) for p in predictions];assert len(rows)==1068
savegz(out/'attributions.jsonl.gz',rows);s=summarize(rows);dump(out/'summary.json',s)
assert time.perf_counter()-start<reg['phase_seconds'] and sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_byte_cap']
dump(out/'run_receipt.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=tested.testsRun,rows=len(rows),targets=len(features),no_model_refit_or_new_forecasts=True,seconds=time.perf_counter()-start))
print(dict(changed=s['changed'],overall=s['overall']))
