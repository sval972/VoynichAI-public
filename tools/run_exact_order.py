"""Frozen E049 training-only graph feasibility experiment."""
import sys,time,traceback
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.corpus.atomic_units import UnitMap
from src.statistics.exact_order import inspect_word,analyze_graph,check_training_record
RULES={'ZL':'STA-Eva_def.bit','IT':'STA-EvaT_def.bit'}
def main():
 out=ROOT/'results/E049/v1';assert not out.exists();reg=load('data/metadata/E049_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 prior=prior_checks();out.mkdir(parents=True);start=time.perf_counter();paths=list(reg['input_hashes'])+['src/statistics/exact_order.py','tests/test_exact_order.py','tools/run_exact_order.py'];dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),protocol_sha256=reg['sha256'],hashes={p:sha(p) for p in paths},main_holdout_used=False))
 try:
  memberships=load('results/E030/v1/memberships.json');split=load('data/metadata/folio_split.json');records=[]
  for r in readgz('results/E030/v1/records.jsonl.gz'):
   s=r['view'].split('|')[0]
   if r['view']!=s+'|strict-v1' or r['locus_id'] not in memberships[s+'|strict-v1|witness_matched']:continue
   check_training_record(r,split);records.append(r)
  maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/f) for s,f in RULES.items()};occ=[]
  for r in records:
   source=r['view'].split('|')[0]
   for i,w in enumerate(r['tokens']):
    units,spans=maps[source].encode(w);assert units==r['units'][i] and spans==r['spans'][i] and maps[source].decode(units)==w
    for panel,seq in [('EVA_CODEPOINT',list(w)),('STA_CANONICAL',units)]:
     occ.append(dict(id=f"{source}|{panel}|{r['locus_id']}|{i}",source=source,panel=panel,locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group'],token_index=i,token=w,units=seq,canonical_spans=spans,**inspect_word(seq)))
  occ.sort(key=lambda r:r['id']);assert len({r['id'] for r in occ})==len(occ);savegz(out/'occurrences.jsonl.gz',occ);configs={};graphrows=[];folio_rows=[]
  for source in RULES:
   for panel in ['EVA_CODEPOINT','STA_CANONICAL']:
    rows=[r for r in occ if r['source']==source and r['panel']==panel];bad=[r for r in rows if r['impossible']];types={r['token'] for r in rows};badtypes={r['token'] for r in bad};key=source+'|'+panel
    conf=dict(loci=len({r['locus_id'] for r in rows}),physical_groups=len({r['folio_group'] for r in rows}),tokens=len(rows),types=len(types),alphabet_size=len({u for r in rows for u in r['units']}),unit_positions=sum(len(r['units']) for r in rows),one_unit_tokens=sum(len(r['units'])==1 for r in rows),impossible_tokens=len(bad),impossible_types=len(badtypes),impossible_token_fraction=len(bad)/len(rows),impossible_type_fraction=len(badtypes)/len(types),graphs={})
    for g in sorted({r['folio_group'] for r in rows}):
     rr=[r for r in rows if r['folio_group']==g];folio_rows.append(dict(source=source,panel=panel,folio_group=g,tokens=len(rr),impossible_tokens=sum(r['impossible'] for r in rr)))
    for scope in ['ALL','INDIVIDUALLY_FEASIBLE']:
     rr=rows if scope=='ALL' else [r for r in rows if not r['impossible']];edges=defaultdict(list)
     for r in rr:
      for e in r['edges']:edges[e['a'],e['b']].append(dict(id=r['id'],position=e['position']))
     for (a,b),support in sorted(edges.items()):graphrows.append(dict(source=source,panel=panel,scope=scope,a=a,b=b,support=support))
     graph=analyze_graph({u for r in rr for u in r['units']},edges);graph['tokens']=len(rr);conf['graphs'][scope]=graph
    configs[key]=conf
  savegz(out/'edges.jsonl.gz',graphrows);dump(out/'folios.json',folio_rows);result=dict(status='complete',created_utc=datetime.now(timezone.utc).isoformat(),configurations=configs,occurrence_rows=len(occ),edge_rows=len(graphrows),elapsed_seconds=time.perf_counter()-start);dump(out/'results.json',result);print(result)
 except Exception:dump(out/'failure.json',dict(status='failed_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
