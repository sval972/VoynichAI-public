from pathlib import Path
import sys,time,json,gzip,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.segment_character_prior import fit,Prior
from src.statistics.character_swap_control import swap_literal
p=load('data/metadata/E524_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E524_plan_binding_v1.json')['bindings']);o=Path('results/E524/v1');segments={r['segment_index']:r for r in load(o/'preserved_segment_inputs.json')};folds=load(o/'frozen_fold_candidate_plan.json');start=time.monotonic();summaries=[]
assert not (o/'fold_0_model.json').exists()
for fi,fold in enumerate(folds):
 assert time.monotonic()-start<p['maximum_seconds'];training=[segments[i]['text'] for i in fold['training_segment_ids']];model=fit(training,5,.5,5);dump(o/f'fold_{fi}_model.json',model);prior=Prior(model);candidates=[dict(identity='ORACLE_TRUTH',pair=None)]+[dict(identity=f'SWAP_{i:02d}',pair=r['pair']) for i,r in enumerate(fold['selected_pairs'])];inputs=[];score_rows=[];aggregates=[]
 for c in candidates:
  texts=[dict(segment_index=i,text=segments[i]['text'] if c['pair'] is None else swap_literal(segments[i]['text'],c['pair'])) for i in fold['evaluation_segment_ids']];inputs.append(dict(**c,segments=texts))
  for order in [0,2,5]:
   values=[];events=unknowns=0
   for s in texts:
    r=prior.score(s['text'],order);score_rows.append(dict(identity=c['identity'],order=order,segment_index=s['segment_index'],result=r));values.append(r['log_probability']);events+=r['events'];unknowns+=r['unknown_occurrences']
   total=math.fsum(values);aggregates.append(dict(identity=c['identity'],order=order,total_log_probability=total,total_events=events,mean_log_probability=total/events,unknown_occurrences=unknowns,length_preference=-events))
 assert len({r['total_events'] for r in aggregates})==1;dump(o/f'fold_{fi}_candidate_inputs.json',inputs);body=''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in score_rows).encode('utf8');(o/f'fold_{fi}_segment_scores.jsonl.gz').write_bytes(gzip.compress(body,mtime=0));dump(o/f'fold_{fi}_aggregate_scores.json',aggregates);ranks=[];missing=[]
 for order in [0,2,5]:
  truth=next(r for r in aggregates if r['identity']=='ORACLE_TRUTH' and r['order']==order);wrong=[r for r in aggregates if r['identity']!='ORACLE_TRUTH' and r['order']==order]
  if not wrong:ranks.append(dict(order=order,status='NO_ELIGIBLE_WRONG_CANDIDATE'));continue
  for field in ['total_log_probability','mean_log_probability']:
   best=max(r[field] for r in wrong);value=truth[field];ranks.append(dict(order=order,field=field,oracle_rank_min=1+sum(r[field]>value+1e-8 for r in wrong),oracle_ties=sum(abs(r[field]-value)<=1e-8 for r in wrong)+1,oracle_minus_best_wrong=value-best,oracle_strictly_best=value>best+1e-8,best_wrong=[r['identity'] for r in wrong if abs(r[field]-best)<=1e-8]))
  top=max(r['total_log_probability'] for r in wrong);missing.append(dict(order=order,truth_absent=True,raw_wrong_winners=[r['identity'] for r in wrong if abs(r['total_log_probability']-top)<=1e-8],calibrated_abstention='UNAVAILABLE'))
 row=dict(fold=fi,group_id=fold['group_id'],training_segments=len(training),evaluation_segments=len(fold['evaluation_segment_ids']),wrong_candidates=len(candidates)-1,equal_event_counts=True,rankings=ranks,missing_answer=missing);summaries.append(row);dump(o/f'fold_{fi}_summary.json',row);dump(o/'progress.json',dict(completed_folds=fi+1,body_seconds=time.monotonic()-start));print(dict(fold=fi,candidates=len(candidates),ranks=[r['oracle_rank_min'] for r in ranks if r.get('field')=='total_log_probability']),flush=True)
primary=[r for f in summaries for r in f['rankings'] if r.get('order')==5 and r.get('field')=='total_log_probability'];summary=dict(status='pass_execution',folds=6,wrong_candidates=sum(f['wrong_candidates'] for f in summaries),P0='PASS_EQUAL_LENGTH',P1='SUPPORTED_ALL_SIX_INTERNAL_CONTROLS' if len(primary)==6 and all(r['oracle_strictly_best'] for r in primary) else 'FAIL_OR_NO_WRONG_CANDIDATE',fold_summaries=summaries,body_seconds=time.monotonic()-start,not_fresh_validation=True,not_dictionary_compatible_confusers=True,no_native_or_protected_values=True);dump(o/'summary.json',summary)
