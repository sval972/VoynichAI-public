import hashlib
from tools.E995_last_eligible_B import parameters,signature
from tools.E991_ledger_io import canonical
def power(seq):
 n=len(seq)
 if n==0:raise ValueError('empty sequence')
 for period in range(1,n+1):
  if n%period==0 and all(seq[i]==seq[i%period]for i in range(n)):return {'length':n,'maximal_exponent':n//period,'primitive_root_length':period,'primitive_root':list(seq[:period])}
 raise AssertionError('positive divisor')
def digest(value):return hashlib.sha256(canonical(value)).hexdigest()
def power_frame(p,seq):
 if type(p)!=dict or any(type(p.get(key))!=int for key in ['length','maximal_exponent','primitive_root_length'])or p!=power(seq):raise ValueError('stored power')
def validate(v,s):
 expected=s['expected'];questions=v['questions'];cells=v['cells'];targets=v['targets'];resources=v['resources'];cache=v['old_neighbor_cache'];old=v['old_question_outcomes'];split=v['split_metadata']
 for rows,count in [(questions,expected['questions']),(cells,expected['cells']),(targets,expected['targets']),(resources,expected['resource_rows']),(cache,expected['distinct_old_shapes']),(old,expected['questions'])]:
  if type(rows)!=list or len(rows)!=count:raise ValueError('full lists')
 if type(split)!=dict:raise ValueError('role table')
 target_ids={};group_members={};parent_ids=set();references=0
 for index,t in enumerate(targets):
  if type(t)!=dict or any(type(t.get(k))!=int or t[k]<0 for k in ['parent_E671_row','E670_type_index'])or type(t.get('word'))!=str or not 1<=len(t['word'])<=32768 or type(t.get('occurrences'))!=int or t['occurrences']<1:raise ValueError('target record')
  group=t.get('cohort'),t.get('source_id'),t.get('representation')
  if group[0]not in [s['primary_edge_cohort'],s['interior_cohort']]or type(group[1])!=str or not group[1]or group[2]not in ['EVA_CODEPOINT','STA_FORMAL']:raise ValueError('group identity')
  p=t.get('power')
  if type(p)!=dict or type(p.get('primitive_root'))!=list or not p['primitive_root']or any(type(unit)!=str or not unit for unit in p['primitive_root'])or type(p.get('maximal_exponent'))!=int or not 2<=p['maximal_exponent']<=32768 or len(set(p['primitive_root']))>2:raise ValueError('NOT_READY_THEOREM_DOMAIN')
  if len(p['primitive_root'])*p['maximal_exponent']>32768:raise ValueError('unit-size cap')
  complete=p['primitive_root']*p['maximal_exponent'];power_frame(p,complete)
  if group[2]=='EVA_CODEPOINT'and complete!=list(t['word']):raise ValueError('EVA source units')
  refs=t.get('references')
  if type(refs)!=list or len(refs)==0:raise ValueError('source references')
  for ref in refs:
   if type(ref)!=dict or type(ref.get('folio_group'))!=str:raise ValueError('reference role key')
   name=ref['folio_group']
   if name not in split or type(split[name])!=dict or split[name].get('split')!='train':raise ValueError('NOT_READY_NONTRAIN_OR_UNASSESSED_REFERENCE')
   references+=1
  h=digest(t);parent=(t['parent_E671_row'],t['representation'])
  if h in target_ids or parent in parent_ids:raise ValueError('target duplication')
  target_ids[h]=index;parent_ids.add(parent);group_members.setdefault(group,[]).append(index)
 witnesses={g[1]for g in group_members};wanted={(c,w,r)for c in [s['primary_edge_cohort'],s['interior_cohort']]for w in witnesses for r in ['EVA_CODEPOINT','STA_FORMAL']}
 if len(witnesses)!=2 or set(group_members)!=wanted:raise ValueError('complete unmerged native groups')
 view_names=set();by_length={}
 for i,row in enumerate(resources):
  if type(row)!=dict or row.get('vocabulary_view')not in expected['vocabularies']or type(row.get('word'))!=str or not 1<=len(row['word'])<=32768:raise ValueError('resource row')
  power_frame(row.get('power'),row['word']);view_names.add(row['vocabulary_view']);by_length.setdefault((row['vocabulary_view'],len(row['word'])),[]).append(i)
 if sorted(view_names)!=expected['vocabularies']:raise ValueError('all resource views')
 owners={};identities=set();operators={};cell_members={}
 for index,cell in enumerate(cells):
  if type(cell)!=dict or type(cell.get('cell_id'))!=int or cell['cell_id']!=index or type(cell.get('question_ids'))!=list or not cell['question_ids']:raise ValueError('cell record')
  group=cell.get('cohort'),cell.get('source_id'),cell.get('representation');op=cell.get('operator');vocab=cell.get('vocabulary_view');L=cell.get('L')
  if group not in group_members or op is not None and(type(op)!=str or not op)or vocab not in view_names or type(L)!=int or L not in s['bounds']:raise ValueError('cell scope')
  identity=(group,op,vocab,L)
  if identity in identities:raise ValueError('duplicate scope cell')
  identities.add(identity);operators.setdefault(group,set()).add(op);members=[]
  for qi in cell['question_ids']:
   if type(qi)!=int or qi<0 or qi>=len(questions)or qi in owners:raise ValueError('question source index')
   owners[qi]=index;row=questions[qi]
   if type(row)!=dict or type(row.get('question_id'))!=int or row['question_id']!=qi or type(row.get('cell_id'))!=int or row['cell_id']!=index or row.get('vocabulary_view')!=vocab:raise ValueError('question identity')
   h=digest(row.get('target'))
   if h not in target_ids:raise ValueError('target full-record equality')
   ti=target_ids[h]
   if ti not in group_members[group]:raise ValueError('target cell group')
   members.append(ti);p=targets[ti]['power'];correct=parameters(p['primitive_root'],p['maximal_exponent'],op,L);actual=row.get('parameters')
   if type(actual)!=dict or actual!=correct or any(type(actual.get(k))!=int for k in ['exponent','L','root_length','copy_units_per_root','initial_copy_run','minimum_block_length','maximum_block_length'])or type(actual.get('all_copy'))!=bool:raise ValueError('fixed source parameters')
  if sorted(members)!=sorted(group_members[group]):raise ValueError('all original cell targets')
 for group,ops in operators.items():
  if None not in ops:raise ValueError('constant baseline')
  if not {unit for index in group_members[group]for unit in targets[index]['power']['primitive_root']}<=ops:raise ValueError('root operator coverage')
  for op in ops:
   for vocab in view_names:
    for L in s['bounds']:
     if(group,op,vocab,L)not in identities:raise ValueError('full operator/resource/bound grid')
 if len(owners)!=len(questions):raise ValueError('question conservation')
 signatures={}
 for index,item in enumerate(cache):
  if type(item)!=dict or type(item.get('cache_id'))!=int or item['cache_id']!=index or type(item.get('representative_question'))!=int or not 0<=item['representative_question']<len(questions):raise ValueError('old cache record')
  request=questions[item['representative_question']];correct=[request['vocabulary_view'],*signature(request['parameters'])];actual=item.get('signature')
  if type(actual)!=list or actual!=correct or any(type(x)!=type(y)for x,y in zip(actual,correct))or tuple(correct)in signatures:raise ValueError('cache query identity')
  signatures[tuple(correct)]=index
  for name in ['neighbor_source_row_ids','non_power_neighbor_source_row_ids']:
   ids=item.get(name)
   if type(ids)!=list or any(type(i)!=int or i<0 or i>=len(resources)for i in ids)or ids!=sorted(set(ids)):raise ValueError('old source IDs')
  if any(i not in set(item['neighbor_source_row_ids'])for i in item['non_power_neighbor_source_row_ids']):raise ValueError('old nonpower relation')
 used=set()
 for i,row in enumerate(questions):
  query=(row['vocabulary_view'],*signature(row['parameters']));used.add(query)
  if query not in signatures:raise ValueError('old query completeness')
  item=cache[signatures[query]];before=old[i];comparison={'question_id':i,'cell_id':row['cell_id'],'cache_id':item['cache_id'],'neighbor_count':len(item['neighbor_source_row_ids']),'non_power_neighbor_count':len(item['non_power_neighbor_source_row_ids']),'status':'WEAK_SHAPE_SUPPORTED'if item['neighbor_source_row_ids']else'NO_SHAPE_NEIGHBOR'}
  if type(before)!=dict or before!=comparison or any(type(before.get(k))!=int for k in ['question_id','cell_id','cache_id','neighbor_count','non_power_neighbor_count']):raise ValueError('old question counts/status')
 if used!=set(signatures):raise ValueError('old cache exhaustiveness')
 return {'recorded_TRAIN_references_checked':references,'groups':len(group_members),'resources_by_len':by_length,'target_inventory_SHA256':digest(targets)}
