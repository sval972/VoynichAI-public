from pathlib import Path
from datetime import datetime,timezone
import sys,json,gzip,math,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E182_allocation_helpers import VIEWS,SCOPES,PERMUTATIONS,read_slots,permutation_rng,contrast,movable_summary
from src.statistics.page_allocation_controls import CountAllocationScorer,shuffled_indices
O=Path('results/E182/v1');r=load('data/metadata/E182_preregistration.json');assert sha(r['protocol'])==r['sha256'] and not (O/'summary.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');started=time.perf_counter();views={};allocations=0;maxbase=0.
for view in VIEWS:
 target=O/view;assert not target.exists();target.mkdir();source=Path('results/E180/v1')/view;rows,slots=read_slots(source/'token_predictions.jsonl.gz',folds,split);reference=load(source/'results.json');fingerprint=load('results/E180/v1/summary.json')['views'][view]['view_fingerprint'];scorer=CountAllocationScorer(slots);observed=scorer.score();bits=math.fsum(observed['page_nll_bits'].values());base=math.fsum(z['base_nll_bits'] for z in slots)
 for name in ('folio_weighted_bits','character_weighted_bits'):assert abs(observed[name]-reference['scores']['M2P_PAGECACHE'][name])<=1e-10
 for page,loss in observed['page_nll_bits'].items():assert abs(loss-next(z['nll_bits'] for z in reference['page_scores'] if z['page']==page and z['model']=='M2P_PAGECACHE'))<=1e-10
 summaries={}
 for scope in SCOPES:
  rng=permutation_rng(fingerprint,scope);values=[];ledger=target/(scope+'.jsonl.gz')
  with ledger.open('xb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as f:
   for n in range(PERMUTATIONS):
    index=shuffled_indices(slots,scope,rng);score=scorer.score(index,scope);total=math.fsum(score['page_nll_bits'].values());baseline=math.fsum(slots[j]['base_nll_bits'] for j in index);delta=abs(baseline-base);maxbase=max(maxbase,delta);assert delta<=1e-10;values.append(total);f.write((json.dumps(dict(permutation=n,donor_indices=index,score=score,total_nll_bits=total,baseline_nll_bits=baseline),separators=(',',':'))+'\n').encode());allocations+=1
    if (n+1)%20==0:f.flush();raw.flush();dump(O/'progress.json',dict(view=view,scope=scope,permutations_completed=n+1,allocations=allocations,seconds=time.perf_counter()-started));print(dict(view=view,scope=scope,permutations=n+1,seconds=time.perf_counter()-started),flush=True)
  summaries[scope]={**contrast(bits,values),**movable_summary(slots,scope), 'observed_pooled_bits_per_character':observed['character_weighted_bits'],'mean_null_pooled_bits_per_character':math.fsum(values)/len(values)/sum(len(z['token']) for z in slots)}
 z=dict(view_fingerprint=fingerprint,slots=len(slots),characters=sum(len(z['token']) for z in slots),observed=observed,observed_total_nll_bits=bits,baseline_total_nll_bits=base,scopes=summaries);dump(target/'results.json',z);views[view]=z;print(dict(view=view,scopes=summaries,seconds=time.perf_counter()-started),flush=True)
pred={scope:all(z['scopes'][scope]['small_tail_prediction_pass'] for z in views.values()) for scope in SCOPES};assert allocations==2388
dump(O/'summary.json',dict(views=views,predictions=pred,all_predictions_pass=all(pred.values()),allocations=allocations,permutations_per_scope_view=199,distinct_fingerprints=len({z['view_fingerprint'] for z in views.values()}),maximum_fixed_base_total_difference=maxbase,TRAIN_archive_only=True,held_out_text_parsed=False,global_base_or_alpha_fitted=False,semantic_or_historical_claim=False));dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),CPU_only=True));print(dict(status='complete',predictions=pred,allocations=allocations))
