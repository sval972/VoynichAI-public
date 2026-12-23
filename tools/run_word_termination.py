"""E046 fixed five-fold word-density experiment, checkpointed per source/fold."""
import sys,time,traceback,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.corpus.atomic_units import UnitMap
from src.statistics.development_models import partition
from src.statistics.word_termination import ALPHABET,RELATIONS,TerminatingWords,pair_info,TailChoices,score_word,summarize
RULES={'ZL':'STA-Eva_def.bit','IT':'STA-EvaT_def.bit'};PANELS=['ALL_EVA','STA_BOUNDARY']
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 out=ROOT/'results/E046/v1';assert not out.exists();reg=load('data/metadata/E046_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256'];prior=prior_checks();out.mkdir(parents=True);start=time.perf_counter();paths=[reg['protocol'],'experiments/E046_density_derivation.md','data/metadata/E046_preregistration.json',reg['prior_seal'],'results/E030/v1/records.jsonl.gz','results/E030/v1/memberships.json','data/metadata/folio_split.json','data/metadata/E005_development_folds.json','src/corpus/atomic_units.py','src/statistics/development_models.py','src/statistics/terminal_correspondences.py','src/statistics/word_termination.py','tests/test_word_termination.py','tools/run_word_termination.py']+['data/raw/E008_sources/'+p for p in RULES.values()];prov=dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),main_holdout_used=False);dump(out/'started.json',prov)
 try:
  members=load('results/E030/v1/memberships.json');split=load('data/metadata/folio_split.json');assert Counter(v['split'] for v in split.values())==dict(train=47,validation=28,test=26);folds=load('data/metadata/E005_development_folds.json')['folds'];records={s:[] for s in RULES}
  for r in readgz('results/E030/v1/records.jsonl.gz'):
   source=r['view'].split('|')[0]
   if r['view']!=source+'|strict-v1' or r['locus_id'] not in set(members[source+'|strict-v1|witness_matched']):continue
   assert r['split']==split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'] and r['locus_type'] in ['P0','P1'] and len(r['tokens'])>=3;records[source].append(r)
  frame=[];byconfig={};maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/name) for s,name in RULES.items()}
  for source in RULES:
   assert len(records[source])==len(members[source+'|strict-v1|witness_matched'])
   for c in ALPHABET:assert maps[source].decode(maps[source].encode(c)[0])==c
   for panel in PANELS:
    rows=[]
    for r in records[source]:
     for i,word in enumerate(r['tokens']):
      assert maps[source].encode(word)==(r['units'][i],r['spans'][i]);role='first' if i==0 else 'last' if i==len(r['tokens'])-1 else 'interior';rows.append(dict(id=r['view']+'|'+r['locus_id']+'|'+str(i),source=source,panel=panel,view=r['view'],locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group'],fold=folds[r['folio_group']],split='train',token_index=i,token=word,line_role=role,line_words=len(r['tokens']),source_sha256=r['source_sha256'],families={rel:pair_info(word,role,rel,maps[source],panel) for rel in RELATIONS}))
    byconfig[source+'|'+panel]=rows;frame+=rows
  savegz(out/'frame.jsonl.gz',frame);completed=[];all_scores={k:[] for k in byconfig}
  for source in RULES:
   for fold in range(5):
    fit,ev=partition(records[source],folds,fold);q=TerminatingWords(w for r in fit for w in r['tokens']);snapshot=dict(source=source,fold=fold,fitting_groups=sorted({r['folio_group'] for r in fit}),evaluation_groups=sorted({r['folio_group'] for r in ev}),fitting_loci=[r['locus_id'] for r in fit],evaluation_loci=[r['locus_id'] for r in ev],fitting_tokens_sha256=digest([r['tokens'] for r in fit]),baseline=q.snapshot());dump(out/('baseline_'+source+'_'+str(fold)+'.json'),snapshot)
    for panel in PANELS:
     rows=byconfig[source+'|'+panel];fitrows=[r for r in rows if r['fold']!=fold];evalrows=[r for r in rows if r['fold']==fold];choices={rel:TailChoices(fitrows,rel) for rel in RELATIONS};counts={rel:c.snapshot() for rel,c in choices.items()};dump(out/('choices_'+source+'_'+panel+'_'+str(fold)+'.json'),dict(source=source,panel=panel,fold=fold,choices=counts));scored=[score_word(r,q,choices) for r in evalrows];savegz(out/('scores_'+source+'_'+panel+'_'+str(fold)+'.jsonl.gz'),scored);all_scores[source+'|'+panel]+=scored
    completed.append(dict(source=source,fold=fold,seconds=time.perf_counter()-start));dump(out/'progress.json',dict(status='partial_completed_folds',completed=completed));print(source,fold,'complete',round(time.perf_counter()-start,2),'seconds',flush=True)
    if time.perf_counter()-start>600:raise TimeoutError('Registered ten-minute cap; completed folds preserved')
  configs={k:summarize(rows) for k,rows in all_scores.items()};decisions={}
  for rel in RELATIONS:
   gates={}
   for source in RULES:
    x=configs[source+'|ALL_EVA']['contrasts'];gates[source]=dict(Q_to_LINE_positive=x['Q->'+rel+'_LINE']['mean_folio_gain']>0,GLOBAL_to_LINE_positive=x[rel+'_GLOBAL->'+rel+'_LINE']['mean_folio_gain']>0,GLOBAL_to_LINE_four_folds=x[rel+'_GLOBAL->'+rel+'_LINE']['positive_folds']>=4)
   decisions[rel]=dict(source_gates=gates,primary_success=all(all(x.values()) for x in gates.values()))
  size=sum(p.stat().st_size for p in out.iterdir() if p.is_file());assert size<80000000;result=dict(status='complete',created_utc=datetime.now(timezone.utc).isoformat(),provenance=prov,source_loci={s:len(v) for s,v in records.items()},frame_rows=len(frame),completed_folds=completed,configurations=configs,decisions=decisions,bytes_before_results=size,elapsed_seconds=time.perf_counter()-start);dump(out/'results.json',result);print('Decisions',decisions,flush=True)
 except Exception:dump(out/'failure.json',dict(status='failed_stop_interpretation',traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
