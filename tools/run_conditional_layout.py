import sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from src.statistics.final_variant_prediction import COHORTS,PANELS
from src.statistics.conditional_layout import analyze
out=ROOT/'results/E037/v1';assert not out.exists();reg=load('data/metadata/E037_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];prior=prior_checks();out.mkdir(parents=True);start=time.perf_counter()
paths=[reg['protocol'],'data/metadata/E037_preregistration.json',reg['prior_seal'],'src/statistics/conditional_layout.py','tests/test_conditional_layout.py','tools/run_conditional_layout.py','results/E031/v1/strata.jsonl.gz','results/E031/v1/results.json','results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','data/metadata/folio_split.json','results/E008/v1/mapping_inventory.json'];prov=dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),main_holdout_used=False);dump(out/'started.json',prov)
try:
 rows=readgz('results/E031/v1/strata.jsonl.gz');old=load('results/E031/v1/results.json');configs={}
 for c in COHORTS:
  for p in PANELS:
   for scope in ['BASE_FOLIO','BASE_FOLIO_PARAGRAPH']:
    key=c+'|'+p+'|'+scope;configs[key]=analyze([r for r in rows if r['configuration']==key],old['configurations'][key]['ready'])
  print('saved',c,flush=True)
 gates={}
 for s in ['ZL','IT']:
  z=configs[s+'|strict-v1|witness_matched|ALL_EVA|BASE_FOLIO'];gates[s]=dict(positive_excess=z['reference']['excess']['decimal']>0,all_single_folio_omissions_positive=all(v['excess']['decimal']>0 for v in z['leave_one_folio_out'].values()))
 d=dict(status='complete',provenance=prov,configurations=configs,decision=dict(gates=gates,direction_criterion=all(v for g in gates.values() for v in g.values())),elapsed_seconds=time.perf_counter()-start,artifacts={p.name:sha(p) for p in out.iterdir() if p.is_file()});dump(out/'results.json',d);print(d['decision']);print('seconds',d['elapsed_seconds'])
except Exception:
 dump(out/'failure.json',dict(traceback=traceback.format_exc()));raise
