from pathlib import Path
from collections import Counter
import sys,time,json,gzip,math,hashlib
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str((Path.cwd()/'envs/E517_indic_transliteration/lib').resolve()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.conllu_surface_preserving import parse_document
from src.corpus.frozen_context_prefix import select_prefix
from src.statistics.frozen_validation_pairs import select
from src.statistics.segment_character_prior import Prior
from src.statistics.character_swap_control import swap_literal
p=load('data/metadata/E525_preregistration.json');verify_bindings(p['bindings']);verify_bindings(p['runtime_bindings']);verify_bindings(load('data/metadata/E525_source_binding_v1.json')['bindings']);o=Path('results/E525/v1');assert not (o/'summary.json').exists();start=time.monotonic();model=load('results/E522/v1/frozen_fitted_model.json');prior=Prior(model);training=[r['scoring_text'] for r in load('results/E520/v1/external_scoring_segments.json')];summaries=[];aggregate_truth={n:dict(total=0.,events=0,unknown=0) for n in [0,2,5]};materialized=[]
for c in load(o/'source_cases.json'):
 assert time.monotonic()-start<600;i=c['case']
 if c['body'] is None:summaries.append(dict(case=i,status='SOURCE_NOT_READY',rankings=[]));continue
 body=Path(c['body']['raw_path']).read_bytes();assert hashlib.sha256(body).hexdigest()==c['body']['sha256'];text=body.decode('utf8');parsed=parse_document(text);assert ''.join(raw for b in parsed['blocks'] for raw in b['raw_lines']).encode('utf8')==body;materialized.append(i);prefix=select_prefix(parsed,100);dump(o/f'case_{i}_preserved_projection.json',parsed);dump(o/f'case_{i}_fixed_prefix_dispositions.json',prefix);admitted=[r for r in prefix if r['status']=='ADMITTED_FIXED_PREFIX_CONTEXT'];texts=[r['text'] for r in admitted];pairs=select(training,texts,c['folder']['group_id'],64,20);dump(o/f'case_{i}_frozen_pair_plan.json',pairs);dump(o/f'case_{i}_pair_plan_binding.json',dict(before_case_scores=True,sha256=hashlib.sha256((o/f'case_{i}_frozen_pair_plan.json').read_bytes()).hexdigest()))
 if not texts:summaries.append(dict(case=i,status='NO_ADMITTED_PREFIX_CONTEXT',rankings=[],prefix_blocks=len(prefix)));continue
 candidates=[dict(identity='ORACLE_TRUTH',pair=None)]+[dict(identity=f'SWAP_{j:02d}',pair=r['pair']) for j,r in enumerate(pairs['selected'])];inputs=[];scores=[];aggregates=[]
 for candidate in candidates:
  segments=[dict(block_ordinal=r['block_ordinal'],text=r['text'] if candidate['pair'] is None else swap_literal(r['text'],candidate['pair'])) for r in admitted];inputs.append(dict(**candidate,segments=segments))
  for order in [0,2,5]:
   values=[];events=unknown=0
   for segment in segments:
    r=prior.score(segment['text'],order);scores.append(dict(identity=candidate['identity'],order=order,block_ordinal=segment['block_ordinal'],result=r));values.append(r['log_probability']);events+=r['events'];unknown+=r['unknown_occurrences']
   total=math.fsum(values);aggregates.append(dict(identity=candidate['identity'],order=order,total_log_probability=total,total_events=events,mean_log_probability=total/events,unknown_occurrences=unknown))
   if candidate['identity']=='ORACLE_TRUTH':aggregate_truth[order]['total']+=total;aggregate_truth[order]['events']+=events;aggregate_truth[order]['unknown']+=unknown
 assert len({r['total_events'] for r in aggregates})==1;dump(o/f'case_{i}_candidate_inputs.json',inputs);(o/f'case_{i}_segment_scores.jsonl.gz').write_bytes(gzip.compress(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in scores).encode('utf8'),mtime=0));dump(o/f'case_{i}_aggregate_scores.json',aggregates);ranks=[];missing=[]
 for order in [0,2,5]:
  actual=next(r for r in aggregates if r['identity']=='ORACLE_TRUTH' and r['order']==order);wrong=[r for r in aggregates if r['identity']!='ORACLE_TRUTH' and r['order']==order]
  if not wrong:continue
  for field in ['total_log_probability','mean_log_probability']:
   best=max(r[field] for r in wrong);value=actual[field];ranks.append(dict(order=order,field=field,oracle_rank_min=1+sum(r[field]>value+1e-8 for r in wrong),oracle_strictly_best=value>best+1e-8,oracle_minus_best_wrong=value-best,best_wrong=[r['identity'] for r in wrong if abs(r[field]-best)<=1e-8]))
  best=max(r['total_log_probability'] for r in wrong);missing.append(dict(order=order,truth_absent=True,raw_wrong_winners=[r['identity'] for r in wrong if abs(r['total_log_probability']-best)<=1e-8],calibrated_abstention='UNAVAILABLE'))
 summary=dict(case=i,status='SCORED_FIXED_VALIDATION',source_identity=c['folder']['source_identity'],group_id=c['folder']['group_id'],prefix_blocks=len(prefix),admitted_contexts=len(texts),dispositions=dict(Counter(r['status'] for r in prefix)),wrong_candidates=len(candidates)-1,rankings=ranks,missing_answer=missing);summaries.append(summary);dump(o/f'case_{i}_summary.json',summary);dump(o/'evaluation_progress.json',dict(completed_cases=len(summaries),body_seconds=time.monotonic()-start));print(dict(case=i,contexts=len(texts),ranks=[r['oracle_rank_min'] for r in ranks if r['field']=='total_log_probability']),flush=True)
for order in [0,2,5]:aggregate_truth[order]['mean']=aggregate_truth[order]['total']/aggregate_truth[order]['events'] if aggregate_truth[order]['events'] else None
test=[r for c in summaries for r in c['rankings'] if r['order']==5 and r['field']=='total_log_probability'];P1='SUPPORTED' if aggregate_truth[5]['events'] and aggregate_truth[5]['mean']>aggregate_truth[0]['mean'] else 'FAIL' if aggregate_truth[5]['events'] else 'NOT_READY';P2='SUPPORTED_ALL_USABLE_FIXED_CASES' if test and all(r['oracle_strictly_best'] for r in test) else 'FAIL' if test else 'NOT_READY';dump(o/'evaluation_exposure_log.json',dict(frozen_evaluation='data/metadata/E525_preregistration.json',PRIOR_VAL_full_text_materialized_cases=materialized,body_prefix_limit=100,other_27_PRIOR_VAL_folders_unopened=True,all_39_PRIOR_FINAL_folders_unopened=True,native_and_old_reference_protected_values=0,no_validation_tuning=True));dump(o/'summary.json',dict(status='pass_execution',P1=P1,P2=P2,aggregate_truth=aggregate_truth,case_summaries=summaries,body_seconds=time.monotonic()-start,model_frozen_unchanged=True,no_validation_tuning=True))
