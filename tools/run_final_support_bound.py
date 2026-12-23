"""E094 weighted final-set bounds; existing training membership only."""
import sys,time,traceback
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.corpus.atomic_units import UnitMap
from src.statistics.native_final_set import constraint_graph
from src.statistics.final_support_bound import bounds,final_audit,FINALS
OUT=ROOT/'results/E094/v1'
def summarize_control(rows):
 return dict(words=len(rows),words_with_final=sum(r['contains_final'] for r in rows),final_occurrences=sum(r['final_count'] for r in rows),multiple_final_words=sum(r['multiple_finals'] for r in rows),nonterminal_final_words=sum(r['nonterminal_final'] for r in rows),per_final={u:sum(p['unit']==u for r in rows for p in r['final_positions']) for u in sorted(FINALS)})
def main():
 assert not OUT.exists();reg=load('data/metadata/E094_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 OUT.mkdir(parents=True);dump(OUT/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E094_preregistration.json'),hashes={p:sha(p) for p in ['tools/run_final_support_bound.py','src/statistics/final_support_bound.py','tests/test_final_support_bound.py','src/statistics/native_final_set.py']},main_holdout_used=False));t=time.perf_counter()
 try:
  source=readgz('results/E030/v1/records.jsonl.gz');split=load('data/metadata/folio_split.json');members=load('results/E030/v1/memberships.json');index={(r['view'],r['locus_id']):r for r in source};maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/p) for s,p in [('ZL','STA-Eva_def.bit'),('IT','STA-EvaT_def.bit')]}
  for r in source:
   assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
   for word,units,spans in zip(r['tokens'],r['units'],r['spans']):assert maps[r['view'].split('|')[0]].encode(word)==(units,spans)
  summary=[];paths=sorted((ROOT/'results/E084/v2').glob('configuration_*.json'));assert len(paths)==32
  for ci,path in enumerate(paths,1):
   old=load(path);name=old['configuration'];s,policy,cohort,panel=name.split('|');view=s+'|'+policy;rows=[index[view,l] for l in members[s+'|'+policy+'|'+cohort]];tokens=[]
   for r in rows:
    for i,(word,units) in enumerate(zip(r['tokens'],r['units'])):tokens.append(dict(token_id=view+'|'+r['locus_id']+'|'+str(i),locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group'],literal=word,units=list(word) if panel=='EVA' else units))
   graph=constraint_graph([r['units'] for r in tokens]);assert graph==old['graph'];result=bounds(graph);subsets=result.pop('compatible_subsets');savegz(OUT/f'subsets_{ci:02}.jsonl.gz',subsets);den=Counter(r['folio_group'] for r in tokens);witnesses=[]
   for mode,m in result['mechanisms'].items():
    for k,chosen in enumerate(m['maximum_sets']):
     units={graph['alphabet'][i] for i in chosen};covered=[r for r in tokens if any(u in units for u in r['units'])];assert len(covered)==m['maximum_support'] and all(sum(u in units for u in r['units'])<=1 for r in tokens);counts=Counter(r['folio_group'] for r in covered);witnesses.append(dict(mechanism=mode,maximum_index=k,indices=chosen,units=sorted(units),covered_tokens=covered,physical_groups=[dict(folio_group=g,words=den[g],covered=counts[g]) for g in sorted(den)]))
   savegz(OUT/f'witnesses_{ci:02}.jsonl.gz',witnesses);row=dict(configuration=name,observed_symbols=len(graph['alphabet']),denominators=old['denominators'],**result);assert len(tokens)==row['denominators']['tokens'];dump(OUT/f'configuration_{ci:02}.json',row);summary.append(row);print(name,[(m,r['maximum_support']) for m,r in result['mechanisms'].items()],flush=True)
  controls={};fit=[dict(token_id=r['token_id'],target=r['target'],group=r['book']) for r in readgz('results/E078/v1/fitting_HE_FINAL.jsonl.gz')];intro=[dict(token_id=s['token_id'],target=s['target'],group=p['paragraph_id']) for p in readgz('results/E087/v1/HE/paragraph_spans.jsonl.gz') for s in p['spans'] if s['kind']=='word' and s['eligible']];assert len(fit)==20000 and len(intro)==2041
  for name,rr in [('HE_BIBLE_FIT',fit),('HE_INTRODUCTION',intro)]:
   audited=final_audit(rr);savegz(OUT/f'{name}_audit.jsonl.gz',audited);controls[name]=dict(**summarize_control(audited),groups=[dict(group=g,**summarize_control([r for r in audited if r['group']==g])) for g in dict.fromkeys(r['group'] for r in audited)])
  dump(OUT/'summary.json',dict(configurations=summary,controls=controls,seconds=time.perf_counter()-t,main_holdout_used=False));dump(OUT/'exposure.json',dict(native_source='E030 frozen training records; no validation/test text',controls='Previously exposed E078 fitting selection and E087 descriptive Hebrew introduction',new_question='Exact maximum supported word count under unchanged E084 mechanism'));assert sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file())<50000000;print('Controls',[(k,{x:v[x] for x in ['words','words_with_final','multiple_final_words','nonterminal_final_words']}) for k,v in controls.items()],flush=True)
 except Exception:
  dump(OUT/'failure.json',dict(status='incomplete_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
