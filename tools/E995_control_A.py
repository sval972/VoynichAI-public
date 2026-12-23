import hashlib
from collections import Counter,defaultdict
from tools.E995_input_contract import pins,unchanged
from tools.E995_input_A import read_all
from tools.E995_validate_A import validate
from tools.E995_last_eligible_A import accepts
from tools.E991_ledger_io import Writer,canonical
def inspect_problem(s,diagnostic,stop_after=None):
 from tools import E995_io as io
 before=pins(s)
 if stop_after is not None:assert type(stop_after)is int and stop_after>=0 and all(d['path'].startswith(io.BASE+'/qualification/')for d in s['inputs'].values())
 v,frames=read_all(s);checked=validate(v,s);source=v['resources'];cache=v['old_neighbor_cache'];questions=v['questions'];cells=v['cells'];old=v['old_question_outcomes'];stem=diagnostic.removesuffix('_diagnostics.json');writer=Writer(io.local(stem+'_ledger.jsonl.gz'),s['ledger_cap']);cache_results=[];completed=baseline=0
 try:
  for item in cache:
   i=item['cache_id'];request=questions[item['representative_question']];p=request['parameters'];vocab=request['vocabulary_view'];old_ids=item['neighbor_source_row_ids']
   if stop_after is not None and completed>=stop_after:
    result=dict(kind='cache',cache_id=i,signature=item['signature'],status='CENSORED',neighbor_source_row_ids=None,non_power_neighbor_source_row_ids=None,added_source_row_ids=None,old_neighbor_subset_verified=None,baseline_equality_verified=None)
   else:
    found=[]
    for d in range(p['minimum_block_length'],p['maximum_block_length']+1):found.extend(j for j in checked['resources_by_len'].get((vocab,p['exponent']*d),[])if accepts(source[j]['word'],p))
    found.sort();old_set=set(old_ids);assert old_set<=set(found),'old immediate-shape subset'
    nonpower=[j for j in found if source[j]['power']['maximal_exponent']%p['exponent']!=0];prior_nonpower=[j for j in old_ids if source[j]['power']['maximal_exponent']%p['exponent']!=0];assert prior_nonpower==item['non_power_neighbor_source_row_ids']
    equal=p['initial_copy_run']==0 or p['all_copy']
    if equal:assert found==old_ids;baseline+=1
    result=dict(kind='cache',cache_id=i,signature=item['signature'],status='COMPLETE',neighbor_source_row_ids=found,non_power_neighbor_source_row_ids=nonpower,added_source_row_ids=[j for j in found if j not in old_set],old_neighbor_subset_verified=True,baseline_equality_verified=True if equal else None);completed+=1;io.write(stem+'_cache_'+str(i).zfill(3)+'.json',result)
   cache_results.append(result);writer.add(result);writer.gzip.flush();writer.file.flush()
  question_results=[]
  for row in questions:
   prior=old[row['question_id']];result=cache_results[prior['cache_id']];ids=result['neighbor_source_row_ids'];question=dict(kind='question',question_id=row['question_id'],cell_id=row['cell_id'],cache_id=result['cache_id'],neighbor_count=None if ids is None else len(ids),non_power_neighbor_count=None if ids is None else len(result['non_power_neighbor_source_row_ids']),added_neighbor_count=None if ids is None else len(result['added_source_row_ids']),status='CENSORED'if ids is None else'NO_SHAPE_NEIGHBOR'if not ids else'WEAK_SHAPE_SUPPORTED');question_results.append(question);writer.add(question)
  cohorts={k:dict(cells=0,excluded=0,weak=0,censored=0,newly_weak=0,cells_with_added_neighbors=0,cells_with_non_power_neighbors=0)for k in [s['primary_edge_cohort'],s['interior_cohort']]};groups={};cell_results=[]
  for cell in cells:
   rows=[question_results[i]for i in cell['question_ids']];zero=[r['question_id']for r in rows if r['neighbor_count']==0];unprocessed=[r['question_id']for r in rows if r['neighbor_count']is None];status='REPEATED_TYPE_COVERAGE_EXCLUDED'if zero else'CENSORED'if unprocessed else'WEAK_REPEATED_TYPE_PASS';old_excluded=any(old[i]['neighbor_count']==0 for i in cell['question_ids']);newweak=old_excluded and status=='WEAK_REPEATED_TYPE_PASS'
   result=dict(kind='cell',cell_id=cell['cell_id'],cell_metadata_SHA256=hashlib.sha256(canonical(cell)).hexdigest(),cohort=cell['cohort'],source_id=cell['source_id'],representation=cell['representation'],vocabulary_view=cell['vocabulary_view'],L=cell['L'],constant_baseline=cell['operator']is None,status=status,zero_neighbor_question_ids=zero,unprocessed_question_ids=unprocessed,old_status='REPEATED_TYPE_COVERAGE_EXCLUDED'if old_excluded else'WEAK_REPEATED_TYPE_PASS',newly_weak=newweak,any_added_neighbor=any(r['added_neighbor_count']is not None and r['added_neighbor_count']>0 for r in rows),any_non_power_neighbor=any(r['non_power_neighbor_count']is not None and r['non_power_neighbor_count']>0 for r in rows))
   if not old_excluded:assert status!='REPEATED_TYPE_COVERAGE_EXCLUDED'
   cell_results.append(result);writer.add(result);key=cell['cohort'],cell['source_id'],cell['representation'];groups.setdefault(key,dict(cells=0,excluded=0,weak=0,censored=0,newly_weak=0,cells_with_added_neighbors=0,cells_with_non_power_neighbors=0))
   for bucket in [cohorts[cell['cohort']],groups[key]]:
    bucket['cells']+=1;bucket[{'REPEATED_TYPE_COVERAGE_EXCLUDED':'excluded','WEAK_REPEATED_TYPE_PASS':'weak','CENSORED':'censored'}[status]]+=1;bucket['newly_weak']+=int(newweak);bucket['cells_with_added_neighbors']+=int(result['any_added_neighbor']);bucket['cells_with_non_power_neighbors']+=int(result['any_non_power_neighbor'])
  for bucket in list(cohorts.values())+list(groups.values()):assert bucket['cells']==bucket['excluded']+bucket['weak']+bucket['censored']
  unchanged(before);receipt=writer.receipt();io.write(stem+'_ledger_complete.json',receipt)
 finally:writer.close()
 complete=completed==len(cache);edge=cohorts[s['primary_edge_cohort']];prediction=None if not complete else edge['weak']==0 and edge['censored']==0 and edge['cells']>0
 rows=[dict(cohort=k[0],source_id=k[1],representation=k[2],**value)for k,value in sorted(groups.items())];io.write(diagnostic,dict(algorithm='STREAM_PREFIX_POWER_INDEXED_CONSTRUCTIVE_LAST_ELIGIBLE_SHAPE',complete_cache_checkpoints=completed,no_native_or_resource_word_or_operator_human_output=True))
 return dict(input_frames=frames,input_counts={k:len(v[k])for k in ['questions','cells','targets','resources','old_neighbor_cache','old_question_outcomes']},target_inventory_SHA256=checked['target_inventory_SHA256'],recorded_TRAIN_references_checked=checked['recorded_TRAIN_references_checked'],mathematical_queries=len(cache),completed_queries=completed,old_neighbor_subset_verified_queries=completed,r0_or_allcopy_equality_verified_queries=baseline,complete=complete,counts_by_cohort=cohorts,counts_by_group=rows,ledger=receipt,prediction_pass=prediction,P1='NEIGHBOR_COVERAGE_CENSORED_OR_UNASSESSED'if prediction is None else'EDGE_OBSTRUCTION_PERSISTS_LAST_ELIGIBLE_RELAXATION'if prediction else'SOME_EDGE_CELLS_HAVE_WEAK_LAST_ELIGIBLE_SUPPORT',fresh_reused_native_TRAIN_body_and_shape_analysis=True,no_validation_final_or_image_input=True,no_shared_key_eligibility_predecessor_or_translation=True)
