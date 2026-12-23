"""E044: fresh training-only support inventory of six preregistered tail pairs."""
import sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.corpus.atomic_units import UnitMap
from src.statistics.terminal_correspondences import RELATIONS,PANELS,extract,summarize,ambiguities
RULES={'ZL':'STA-Eva_def.bit','IT':'STA-EvaT_def.bit'}
def main():
 out=ROOT/'results/E044/v1';assert not out.exists();reg=load('data/metadata/E044_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];prior=prior_checks();out.mkdir(parents=True);start=time.perf_counter()
 paths=['results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','data/metadata/folio_split.json','src/corpus/atomic_units.py','src/statistics/terminal_correspondences.py','tools/run_competing_tail_support.py','tests/test_terminal_correspondences.py']+[f'data/raw/E008_sources/{f}' for f in RULES.values()]
 prov=dict(created_utc=datetime.now(timezone.utc).isoformat(),protocol_sha256=reg['sha256'],hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),main_holdout_used=False);dump(out/'started.json',prov)
 try:
  membership=load('results/E030/v1/memberships.json');split=load('data/metadata/folio_split.json');records=[];allrecords=readgz('results/E030/v1/records.jsonl.gz')
  allowed={s:set(membership[s+'|strict-v1|witness_matched']) for s in RULES}
  for r in allrecords:
   source=r['view'].split('|')[0]
   if r['view']!=source+'|strict-v1' or r['locus_id'] not in allowed[source]:continue
   assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'];records.append(r)
  assert all(sum(r['view'].startswith(s+'|') for r in records)==len(allowed[s]) for s in RULES)
  maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/f) for s,f in RULES.items()};events,transforms=extract(records,maps);assert len({e['id'] for e in events})==len(events)
  savegz(out/'events.jsonl.gz',events);savegz(out/'transformations.jsonl.gz',transforms);configs={};strata=[]
  for source in RULES:
   for relation in RELATIONS:
    for panel in PANELS:
     stats,ss=summarize(events,source,relation,panel);configs['|'.join([source,relation,panel])]=stats;strata+=ss
  savegz(out/'strata.jsonl.gz',strata);ambstats={};ambrows=[]
  for source in RULES:
   for panel in PANELS:
    stats,rr=ambiguities(events,strata,source,panel);ambstats[source+'|'+panel]=stats;ambrows+=rr
  savegz(out/'ambiguity.jsonl.gz',ambrows);agreement={};decision={}
  for relation in RELATIONS:
   decision[relation]=dict(surface_case_ready=all(configs[s+'|'+relation+'|ALL_EVA']['case_ready'] for s in RULES),canonical_case_ready=all(configs[s+'|'+relation+'|'+p]['case_ready'] for s in RULES for p in PANELS))
   for panel in PANELS:
    for kind in ['paired','contrast']:
     sets={s:{(x['base'],x['folio_group']) for x in strata if x['source']==s and x['relation']==relation and x['panel']==panel and x[kind]} for s in RULES};agreement['|'.join([relation,panel,kind])]=dict(both=[list(x) for x in sorted(sets['ZL']&sets['IT'])],ZL_only=[list(x) for x in sorted(sets['ZL']-sets['IT'])],IT_only=[list(x) for x in sorted(sets['IT']-sets['ZL'])])
  dump(out/'witness_agreement.json',agreement)
  old=load('results/E031/v1/results.json')['configurations']
  for source in RULES:
   for panel,oldpanel in [('ALL_EVA','ALL_EVA'),('STA_BOUNDARY','STA_STANDALONE')]:
    new=configs[source+'|RM|'+panel];v=old[source+'|strict-v1|witness_matched|'+oldpanel+'|BASE_FOLIO'];assert new['candidate_matches']==v['all_final_rm_tokens'];assert new['eligible_matches']==v['comparison_pool'];assert new['panel_matches']==v['panel_occurrences'];assert new['contrast_occurrences']==v['variable_occurrences'];assert {k.replace('_A','_r').replace('_B','_m'):n for k,n in new['contrast_cells'].items()}==v['variable_counts']
  assert sum(p.stat().st_size for p in out.iterdir())<40000000
  result=dict(status='complete',created_utc=datetime.now(timezone.utc).isoformat(),provenance=prov,source_loci={s:len(allowed[s]) for s in RULES},candidate_matches=len(events),transformation_fixtures=len(transforms),stratum_rows=len(strata),ambiguity_rows=len(ambrows),configurations=configs,ambiguity=ambstats,decision=decision,elapsed_seconds=time.perf_counter()-start);dump(out/'results.json',result);print(dict(decision=decision,ambiguity=ambstats,candidates=len(events),seconds=result['elapsed_seconds']))
 except Exception:dump(out/'failure.json',dict(status='failed_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
