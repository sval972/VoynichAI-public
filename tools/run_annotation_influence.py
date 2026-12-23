import json,sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.statistics.annotation_influence import inventory,audit
from src.statistics.final_variant_prediction import COHORTS,PANELS
out=ROOT/'results/E035/v1';assert not out.exists();reg=load('data/metadata/E035_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];checks=prior_checks();out.mkdir(parents=True);start=time.perf_counter()
paths=[reg['protocol'],'data/metadata/E035_preregistration.json',reg['prior_seal'],'data/processed/loci.jsonl','data/metadata/folio_split.json','src/statistics/annotation_influence.py','tests/test_annotation_influence.py','tools/run_annotation_influence.py','results/E032/v1/results.json']+[f'results/E032/v1/scores_{i}_{j}.jsonl.gz' for i in range(4) for j in range(5)]
prov=dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(checks),main_holdout_text_computation=False);dump(out/'started.json',prov)
try:
 with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as f:rows=inventory(json.loads(line) for line in f)
 split=load('data/metadata/folio_split.json')
 for row in rows:assert split[row['folio_group']]['split']=='train'
 savegz(out/'comments.jsonl.gz',rows);flags={s:{r['locus_id'] for r in rows if r['source']==s and r['raised_mention']} for s in ('ZL','IT')};coverage={}
 for s in flags:
  rr=[r for r in rows if r['source']==s];coverage[s]=dict(training_loci=len(rr),with_any_inline_comment=sum(bool(r['comments']) for r in rr),raised_mention_loci=len(flags[s]),matching_comments=[dict(locus_id=r['locus_id'],page=r['page'],comment=c) for r in rr for c in r['comments'] if c['raised_mention']])
 configs={}
 for i,cohort in enumerate(COHORTS):
  scores=sum((readgz(f'results/E032/v1/scores_{i}_{j}.jsonl.gz') for j in range(5)),[])
  for panel in PANELS:
   selected=[r for r in scores if r['panel']==panel];source=cohort.split('|')[0]
   for mode in ('SOURCE','WITNESS_UNION'):configs[cohort+'|'+panel+'|'+mode]=audit(selected,flags[source] if mode=='SOURCE' else flags['ZL']|flags['IT'])
 decision={}
 for s in ('ZL','IT'):
  z=configs[s+'|strict-v1|witness_matched|ALL_EVA|WITNESS_UNION']['omitting_marked']['mean_folio_bpc'];decision[s]=z['BASE']-z['LINE']
 result=dict(status='complete',provenance=prov,coverage=coverage,configurations=configs,primary_union_omission_gain=decision,elapsed_seconds=time.perf_counter()-start,artifacts={p.name:sha(p) for p in out.iterdir() if p.is_file()});dump(out/'results.json',result)
 print('coverage',coverage);print('primary omission gains',decision);print('seconds',result['elapsed_seconds'])
except Exception:
 dump(out/'failure.json',dict(traceback=traceback.format_exc()));raise
