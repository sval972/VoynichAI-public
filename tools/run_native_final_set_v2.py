"""E084: frozen E030 training memberships, no new normalization."""
import sys,time,traceback
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz
from src.corpus.atomic_units import UnitMap
from src.statistics.native_final_set_v2 import constraint_graph,solve_graph,capacity
OUT=ROOT/'results/E084/v2'
def main():
 assert not OUT.exists();reg=load('data/metadata/E084_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h,p
 for p,h in load('data/metadata/E084_repair_v2.json')['hashes'].items():assert sha(p)==h,p
 OUT.mkdir(parents=True);start=time.perf_counter();dump(OUT/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),runner_sha256=sha(__file__),module_sha256=sha('src/statistics/native_final_set_v2.py')))
 try:
  source=readgz('results/E030/v1/records.jsonl.gz');split=load('data/metadata/folio_split.json');members=load('results/E030/v1/memberships.json');by={(r['view'],r['locus_id']):r for r in source};assert len(by)==len(source)
  maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/p) for s,p in [('ZL','STA-Eva_def.bit'),('IT','STA-EvaT_def.bit')]}
  for r in source:
   assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
   for word,units,spans in zip(r['tokens'],r['units'],r['spans']):assert maps[r['view'].split('|')[0]].encode(word)==(units,spans)
  configs=[]
  for member,loci in sorted(members.items()):
   view='|'.join(member.split('|')[:2]);rows=[by[view,l] for l in loci]
   for panel in ['EVA','STA']:
    words=[];tokens=[]
    for r in rows:
     for ti,(literal,units) in enumerate(zip(r['tokens'],r['units'])):
      word=list(literal) if panel=='EVA' else units;words.append(word);tokens.append(dict(id=view+'|'+r['locus_id']+'|'+str(ti),locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group'],token_index=ti,literal=literal,units=word))
    graph=constraint_graph(words);solution=solve_graph(graph);support=[]
    for i,u in enumerate(graph['alphabet']):
     support.append(dict(unit=u,occurrences=graph['frequency'][i],literal_types=len({t['literal'] for t in tokens if u in t['units']}),physical_groups=sorted({t['folio_group'] for t in tokens if u in t['units']})))
    five=solution.pop('five_sets');solution['five_set_count']=len(five);solution['five_set_path']='five_sets_'+str(len(configs)+1).zfill(2)+'.jsonl.gz';savegz(OUT/solution['five_set_path'],five)
    witness_ids=sorted({w for _,w in graph['repeated']}|{w for _,_,w in graph['edges']});key=member+'|'+panel
    row=dict(configuration=key,denominators=dict(loci=len(rows),physical_groups=len({r['folio_group'] for r in rows}),tokens=len(words),literal_types=len({t['literal'] for t in tokens}),unit_occurrences=sum(map(len,words))),graph=graph,solution=solution,capacity=capacity(len(graph['alphabet']),solution['alpha']),support=support,witnesses=[dict(word_index=i,**tokens[i]) for i in witness_ids]);configs.append(row)
    dump(OUT/('configuration_'+str(len(configs)).zfill(2)+'.json'),row);print(key,len(graph['alphabet']),solution['alpha'],solution['five_set_count'],row['capacity']['missing_allowed_feasible'],flush=True)
    assert sum(p.stat().st_size for p in OUT.parent.rglob('*') if p.is_file())<100000000
  dump(OUT/'summary.json',dict(status='complete',configurations=[{k:r[k] for k in ['configuration','denominators','capacity']}|dict(alpha=r['solution']['alpha'],five_sets=r['solution']['five_set_count'],maximum=[r['graph']['alphabet'][i] for i in r['solution']['first_maximum']]) for r in configs],seconds=time.perf_counter()-start,main_holdout_used=False))
  dump(OUT/'exposure.json',dict(source='results/E030/v1/records.jsonl.gz',training_only=True,main_validation_test_text_read=False,adaptive_training_diagnostic=True,new_native_question='Exact preserved-final-set feasibility across frozen representations'))
 except Exception:
  dump(OUT/'failure.json',dict(status='incomplete_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
