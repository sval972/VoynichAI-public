import hashlib
from tools.E995_input_contract import pins,unchanged
from tools.E995_input_B import read_all
from tools.E995_validate_B import validate
from tools.E995_last_eligible_B import accepts
from tools.E991_ledger_io import Writer,canonical
def inspect_problem(s,diagnostic,stop_after=None):
 from tools import E995_io as env
 initial=pins(s)
 if stop_after is not None:
  assert type(stop_after)==int and stop_after>=0 and all(x['path'].startswith(env.BASE+'/qualification/')for x in s['inputs'].values())
 data,frames=read_all(s);proof=validate(data,s);source=data['resources'];requests=data['questions'];old_cache=data['old_neighbor_cache'];old_answers=data['old_question_outcomes'];stem=diagnostic.removesuffix('_diagnostics.json');writer=Writer(env.local(stem+'_ledger.jsonl.gz'),s['ledger_cap']);computed=equal_checks=0;cache_rows=[]
 try:
  for index,old in enumerate(old_cache):
   query=requests[old['representative_question']];p=query['parameters'];known=old['neighbor_source_row_ids']
   if stop_after is not None and computed>=stop_after:row={'kind':'cache','cache_id':index,'signature':old['signature'],'status':'CENSORED','neighbor_source_row_ids':None,'non_power_neighbor_source_row_ids':None,'added_source_row_ids':None,'old_neighbor_subset_verified':None,'baseline_equality_verified':None}
   else:
    matches=[];nonpower=[]
    for i,item in enumerate(source):
     if item['vocabulary_view']==query['vocabulary_view']and accepts(item['word'],p):
      matches.append(i)
      if item['power']['maximal_exponent']%p['exponent']!=0:nonpower.append(i)
    match_set=set(matches);assert all(i in match_set for i in known)
    assert old['non_power_neighbor_source_row_ids']==[i for i in known if source[i]['power']['maximal_exponent']%p['exponent']!=0]
    ordinary=(p['initial_copy_run']==0 or p['all_copy'])
    if ordinary:assert known==matches;equal_checks+=1
    previous=set(known);row={'kind':'cache','cache_id':index,'signature':old['signature'],'status':'COMPLETE','neighbor_source_row_ids':matches,'non_power_neighbor_source_row_ids':nonpower,'added_source_row_ids':[i for i in matches if i not in previous],'old_neighbor_subset_verified':True,'baseline_equality_verified':True if ordinary else None};computed+=1;env.write(stem+'_cache_'+str(index).zfill(3)+'.json',row)
   cache_rows.append(row);writer.add(row);writer.gzip.flush();writer.file.flush()
  outputs=[]
  for index,request in enumerate(requests):
   cache=cache_rows[old_answers[index]['cache_id']];found=cache['neighbor_source_row_ids'];row={'kind':'question','question_id':index,'cell_id':request['cell_id'],'cache_id':cache['cache_id'],'neighbor_count':None if found is None else len(found),'non_power_neighbor_count':None if found is None else len(cache['non_power_neighbor_source_row_ids']),'added_neighbor_count':None if found is None else len(cache['added_source_row_ids']),'status':'CENSORED'if found is None else'WEAK_SHAPE_SUPPORTED'if len(found)>0 else'NO_SHAPE_NEIGHBOR'};outputs.append(row);writer.add(row)
  summary={k:dict(cells=0,excluded=0,weak=0,censored=0,newly_weak=0,cells_with_added_neighbors=0,cells_with_non_power_neighbors=0)for k in [s['primary_edge_cohort'],s['interior_cohort']]};by_group={}
  for cell in data['cells']:
   ids=cell['question_ids'];zeros=[i for i in ids if outputs[i]['neighbor_count']==0];missing=[i for i in ids if outputs[i]['neighbor_count']is None]
   if zeros:status='REPEATED_TYPE_COVERAGE_EXCLUDED'
   elif missing:status='CENSORED'
   else:status='WEAK_REPEATED_TYPE_PASS'
   old_zero=any(old_answers[i]['neighbor_count']==0 for i in ids);became_weak=old_zero and status=='WEAK_REPEATED_TYPE_PASS';added=any(outputs[i]['added_neighbor_count']is not None and outputs[i]['added_neighbor_count']>0 for i in ids);nonpower=any(outputs[i]['non_power_neighbor_count']is not None and outputs[i]['non_power_neighbor_count']>0 for i in ids)
   if not old_zero:assert status!='REPEATED_TYPE_COVERAGE_EXCLUDED'
   row={'kind':'cell','cell_id':cell['cell_id'],'cell_metadata_SHA256':hashlib.sha256(canonical(cell)).hexdigest(),'cohort':cell['cohort'],'source_id':cell['source_id'],'representation':cell['representation'],'vocabulary_view':cell['vocabulary_view'],'L':cell['L'],'constant_baseline':cell['operator']is None,'status':status,'zero_neighbor_question_ids':zeros,'unprocessed_question_ids':missing,'old_status':'REPEATED_TYPE_COVERAGE_EXCLUDED'if old_zero else'WEAK_REPEATED_TYPE_PASS','newly_weak':became_weak,'any_added_neighbor':added,'any_non_power_neighbor':nonpower};writer.add(row)
   group=(cell['cohort'],cell['source_id'],cell['representation'])
   if group not in by_group:by_group[group]=dict(cells=0,excluded=0,weak=0,censored=0,newly_weak=0,cells_with_added_neighbors=0,cells_with_non_power_neighbors=0)
   for stats in [summary[cell['cohort']],by_group[group]]:
    stats['cells']+=1
    if status=='REPEATED_TYPE_COVERAGE_EXCLUDED':stats['excluded']+=1
    elif status=='WEAK_REPEATED_TYPE_PASS':stats['weak']+=1
    else:stats['censored']+=1
    if became_weak:stats['newly_weak']+=1
    if added:stats['cells_with_added_neighbors']+=1
    if nonpower:stats['cells_with_non_power_neighbors']+=1
  for row in list(summary.values())+list(by_group.values()):assert row['cells']==sum(row[k]for k in ['excluded','weak','censored'])
  unchanged(initial);saved=writer.receipt();env.write(stem+'_ledger_complete.json',saved)
 finally:writer.close()
 complete=computed==len(old_cache);edge=summary[s['primary_edge_cohort']];pred=None if not complete else bool(edge['cells']>0 and edge['excluded']==edge['cells']);groups=[{'cohort':g[0],'source_id':g[1],'representation':g[2],**by_group[g]}for g in sorted(by_group)];env.write(diagnostic,dict(algorithm='BOUNDED_ZLIB_DIVISOR_POWER_FULL_RESOURCE_BLOCK_COMPARISON',complete_cache_checkpoints=computed,no_native_or_resource_word_or_operator_human_output=True))
 return {'input_frames':frames,'input_counts':{key:len(data[key])for key in ['questions','cells','targets','resources','old_neighbor_cache','old_question_outcomes']},'target_inventory_SHA256':proof['target_inventory_SHA256'],'recorded_TRAIN_references_checked':proof['recorded_TRAIN_references_checked'],'mathematical_queries':len(old_cache),'completed_queries':computed,'old_neighbor_subset_verified_queries':computed,'r0_or_allcopy_equality_verified_queries':equal_checks,'complete':complete,'counts_by_cohort':summary,'counts_by_group':groups,'ledger':saved,'prediction_pass':pred,'P1':'NEIGHBOR_COVERAGE_CENSORED_OR_UNASSESSED'if pred is None else'EDGE_OBSTRUCTION_PERSISTS_LAST_ELIGIBLE_RELAXATION'if pred else'SOME_EDGE_CELLS_HAVE_WEAK_LAST_ELIGIBLE_SUPPORT','fresh_reused_native_TRAIN_body_and_shape_analysis':True,'no_validation_final_or_image_input':True,'no_shared_key_eligibility_predecessor_or_translation':True}
