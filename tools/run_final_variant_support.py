"""E031 support-only run, preserving every candidate and fixed context cell."""
import argparse,json,platform,sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,savegz,readgz,prior_checks
from src.corpus.atomic_units import UnitMap
from src.statistics.final_variant_support import extract,summarize,SCOPES,PANELS
RULES={'ZL':'STA-Eva_def.bit','IT':'STA-EvaT_def.bit'}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E031/v1');args=ap.parse_args();out=(ROOT/args.output).resolve()
 assert out.is_relative_to(ROOT)
 if out.exists():raise FileExistsError('Keep existing/partial run')
 reg=load('data/metadata/E031_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256']
 checks=prior_checks();out.mkdir(parents=True);start=time.perf_counter()
 files=['experiments/E031_context_support_protocol_v1.md','data/metadata/E031_preregistration.json','results/E030/report_artifact_manifest.json','results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','results/E030/v1/results.json','data/metadata/folio_split.json','data/metadata/E005_development_folds.json','src/corpus/atomic_units.py','src/statistics/final_variant_support.py','tests/test_final_variant_support.py','tests/test_atomic_units.py','tools/run_final_variant_support.py','tools/run_positional_inventory.py']+[f'data/raw/E008_sources/{f}' for f in RULES.values()]
 prov=dict(created_utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),command='python tools/run_final_variant_support.py --output '+args.output,hashes={p:sha(p) for p in files},prior_unique_hash_checks=len(checks),main_holdout_used=False)
 dump(out/'started.json',prov)
 try:
  records=readgz('results/E030/v1/records.jsonl.gz');split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds']
  for r in records:assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'] and folds[r['folio_group']] in range(5)
  maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/f) for s,f in RULES.items()};events,transforms=extract(records,maps,folds)
  assert len({e['id'] for e in events})==len(events)
  savegz(out/'candidates.jsonl.gz',events);savegz(out/'transformations.jsonl.gz',transforms)
  old=load('results/E030/v1/results.json')['configurations'];members=load('results/E030/v1/memberships.json')
  totals=Counter(e['view'] for e in events)
  for view,total in totals.items():assert total==sum(u['final'] for u in old[view+'|native|EVA']['units'] if u['unit'] in ('r','m'))
  configurations={};strata=[];cohorts={}
  for key,loci in sorted(members.items()):
   view='|'.join(key.split('|')[:2]);allowed=set(loci);selected=[e for e in events if e['view']==view and e['locus_id'] in allowed]
   cohorts[key]=[e['id'] for e in selected]
   for panel in PANELS:
    for scope in SCOPES:
     config=key+'|'+panel+'|'+scope;stats,ss=summarize(selected,panel,scope);configurations[config]=stats
     strata.extend(dict(configuration=config,**x) for x in ss)
  assert len(configurations)==128;savegz(out/'strata.jsonl.gz',strata);dump(out/'candidate_memberships.json',cohorts)
  primary={s+'|'+p:configurations[s+'|strict-v1|witness_matched|'+p+'|BASE_FOLIO']['ready'] for s in RULES for p in PANELS}
  surface=all(primary[s+'|ALL_EVA'] for s in RULES);standalone=surface and all(primary[s+'|STA_STANDALONE'] for s in RULES)
  decision=dict(primary_configurations=primary,surface_model_design_ready=surface,standalone_unit_model_design_ready=standalone,interpretation='Readiness only; no allograph identity, effect estimate or language conclusion')
  result=dict(status='complete',provenance=prov,candidate_count=len(events),transformations=len(transforms),configuration_count=128,stratum_rows=len(strata),configurations=configurations,decision=decision,elapsed_seconds=time.perf_counter()-start,artifacts={p.name:sha(p) for p in sorted(out.iterdir()) if p.is_file()})
  dump(out/'results.json',result);print(json.dumps(dict(status='complete',seconds=result['elapsed_seconds'],candidates=len(events),transformations=len(transforms),strata=len(strata),bytes=sum(p.stat().st_size for p in out.iterdir()))))
 except Exception:
  dump(out/'failure.json',dict(status='failed_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
