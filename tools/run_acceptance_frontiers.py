"""E058 saved-score-only post-outcome oracle curves."""
import sys,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
from src.statistics.acceptance_frontier import frontier
reg=load('data/metadata/E058_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
prior=prior_checks();out=ROOT/'results/E058/v1';assert not out.exists();out.mkdir(parents=True);start=time.perf_counter();paths=['src/statistics/acceptance_frontier.py','tests/test_acceptance_frontier.py','tools/run_acceptance_frontiers.py'];dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),native_text_accessed=False));curves={}
for eid,field in [('E056','panels'),('E057','configurations')]:
 result=load(f'results/{eid}/v1/results.json')
 for name,p in result[field].items():
  for role in ['calibration','evaluation']:
   rows=[r for r in p['rows'] if r['role']==role];key=eid+'|'+name+'|'+role;curves[key]=dict(experiment=eid,configuration=name,role=role,**frontier(rows));print(key,'zero-error',curves[key]['zero_error_max_correct'],'/',len(rows),'target',curves[key]['target_minimum'],flush=True)
dump(out/'results.json',dict(status='complete_pending_independent_verification',curves=curves,elapsed_seconds=time.perf_counter()-start,oracle_only=True,deployed_thresholds=False,native_text_accessed=False))
