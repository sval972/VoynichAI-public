import sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.statistics.final_variant_prediction import COHORTS,PANELS
from src.statistics.pooled_layout import PooledChoices,score,summarize,decision
out=ROOT/'results/E036/v1';assert not out.exists();reg=load('data/metadata/E036_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];checks=prior_checks();out.mkdir(parents=True);start=time.perf_counter()
paths=[reg['protocol'],'data/metadata/E036_preregistration.json',reg['prior_seal'],'src/statistics/pooled_layout.py','tests/test_pooled_layout.py','tools/run_pooled_layout.py','src/statistics/final_variant_prediction.py','results/E032/v1/validation.json','results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','results/E008/v1/mapping_inventory.json','data/metadata/E005_development_folds.json','data/metadata/folio_split.json']+[f'results/E032/v1/{kind}_{i}_{j}.jsonl.gz' for kind in ['fit','scores'] for i in range(4) for j in range(5)]
prov=dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(checks),main_holdout_used=False);dump(out/'started.json',prov)
try:
 configs={};total=0
 for ci,cohort in enumerate(COHORTS):
  rows=[]
  for fold in range(5):
   old=readgz(f'results/E032/v1/fit_{ci}_{fold}.jsonl.gz')[0];models={p:PooledChoices(old['choices'][p]) for p in PANELS}
   snap=dict(cohort=cohort,fold=fold,fit_groups=old['fit_groups'],evaluation_groups=old['evaluation_groups'],choices={p:m.snapshot() for p,m in models.items()},pooled_rates={p:{kind:{role:m.qs('',role if kind=='LINE' else 'interior',role if kind=='MARKER' else 'unmarked_unknown')['POOL_'+kind] for role in m.pools[kind]} for kind in ['LINE','MARKER']} for p,m in models.items()})
   savegz(out/f'fit_{ci}_{fold}.jsonl.gz',[snap]);rr=[score(r,models[r['panel']]) for r in readgz(f'results/E032/v1/scores_{ci}_{fold}.jsonl.gz')];savegz(out/f'scores_{ci}_{fold}.jsonl.gz',rr);rows.extend(rr)
  for p in PANELS:
   rr=[r for r in rows if r['panel']==p];configs[cohort+'|'+p]=dict(original=summarize(rr),omitting_known_raised=summarize([r for r in rr if r['locus_id']!='f85r1.12']))
  total+=len(rows);print('saved cohort',ci+1,flush=True)
 result=dict(status='complete',provenance=prov,configurations=configs,decision=decision(configs),score_rows=total,elapsed_seconds=time.perf_counter()-start,artifacts={p.name:sha(p) for p in out.iterdir() if p.is_file()});dump(out/'results.json',result);print(result['decision']);print('seconds',result['elapsed_seconds'])
except Exception:
 dump(out/'failure.json',dict(traceback=traceback.format_exc()));raise
