import hashlib
from collections import defaultdict
from tools.E995_last_eligible_A import parameters,signature
from tools.E991_ledger_io import canonical
def power(seq):
 if not seq:raise ValueError('nonempty sequence')
 n=len(seq);prefix=[0]*n
 for i in range(1,n):
  j=prefix[i-1]
  while j and seq[i]!=seq[j]:j=prefix[j-1]
  if seq[i]==seq[j]:j+=1
  prefix[i]=j
 period=n-prefix[-1]
 if n%period:period=n
 return dict(length=n,maximal_exponent=n//period,primitive_root_length=period,primitive_root=list(seq[:period]))
def hash_value(v):return hashlib.sha256(canonical(v)).hexdigest()
def check_power(p,seq):
 if type(p)is not dict or any(type(p.get(k))is not int for k in ['length','maximal_exponent','primitive_root_length'])or p!=power(seq):raise ValueError('power frame')
def validate(v,s):
 ex=s['expected'];q=v['questions'];cells=v['cells'];targets=v['targets'];source=v['resources'];cache=v['old_neighbor_cache'];old=v['old_question_outcomes'];split=v['split_metadata']
 for rows,want in [(q,ex['questions']),(cells,ex['cells']),(targets,ex['targets']),(source,ex['resource_rows']),(cache,ex['distinct_old_shapes']),(old,ex['questions'])]:
  if type(rows)is not list or len(rows)!=want:raise ValueError('complete input counts')
 if type(split)is not dict:raise ValueError('split metadata')
 groups=defaultdict(list);target_hashes={};parent_keys=set();references=0
 for target in targets:
  if type(target)is not dict or any(type(target.get(k))is not int or target[k]<0 for k in ['parent_E671_row','E670_type_index'])or type(target.get('word'))is not str or not 1<=len(target['word'])<=32768 or type(target.get('occurrences'))is not int or target['occurrences']<1:raise ValueError('target frame')
  if target.get('cohort')not in [s['primary_edge_cohort'],s['interior_cohort']]or type(target.get('source_id'))is not str or not target['source_id']or target.get('representation')not in ['EVA_CODEPOINT','STA_FORMAL']:raise ValueError('native group')
  p=target.get('power')
  if type(p)is not dict or type(p.get('primitive_root'))is not list or not p['primitive_root']or any(type(u)is not str or not u for u in p['primitive_root'])or type(p.get('maximal_exponent'))is not int or not 2<=p['maximal_exponent']<=32768 or len(set(p['primitive_root']))>2:raise ValueError('NOT_READY_THEOREM_DOMAIN')
  if len(p['primitive_root'])*p['maximal_exponent']>32768:raise ValueError('target unit cap')
  seq=p['primitive_root']*p['maximal_exponent']
  check_power(p,seq)
  if target['representation']=='EVA_CODEPOINT'and seq!=list(target['word']):raise ValueError('EVA power/source correspondence')
  refs=target.get('references')
  if type(refs)is not list or not refs:raise ValueError('native references')
  for ref in refs:
   if type(ref)is not dict or type(ref.get('folio_group'))is not str or ref['folio_group']not in split or type(split[ref['folio_group']])is not dict or split[ref['folio_group']].get('split')!='train':raise ValueError('NOT_READY_NONTRAIN_OR_UNASSESSED_REFERENCE')
   references+=1
  key=target['parent_E671_row'],target['representation'];h=hash_value(target)
  if key in parent_keys or h in target_hashes:raise ValueError('duplicate target')
  parent_keys.add(key);target_hashes[h]=target;groups[target['cohort'],target['source_id'],target['representation']].append(h)
 witnesses={g[1]for g in groups};cohorts={s['primary_edge_cohort'],s['interior_cohort']}
 if len(witnesses)!=2 or set(groups)!={(c,w,r)for c in cohorts for w in witnesses for r in ['EVA_CODEPOINT','STA_FORMAL']}:raise ValueError('complete separate witness/cohort/representation groups')
 resources_by_len=defaultdict(list);views=set()
 for i,row in enumerate(source):
  if type(row)is not dict or row.get('vocabulary_view')not in ex['vocabularies']or type(row.get('word'))is not str or not 1<=len(row['word'])<=32768:raise ValueError('resource frame')
  check_power(row.get('power'),row['word']);views.add(row['vocabulary_view']);resources_by_len[row['vocabulary_view'],len(row['word'])].append(i)
 if sorted(views)!=ex['vocabularies']:raise ValueError('resource views')
 identities=set();group_ops=defaultdict(set);question_owner={};seen_signatures=set();cache_by_sig={}
 for i,cell in enumerate(cells):
  if type(cell)is not dict or type(cell.get('cell_id'))is not int or cell['cell_id']!=i or type(cell.get('question_ids'))is not list or not cell['question_ids']:raise ValueError('cell frame')
  group=cell.get('cohort'),cell.get('source_id'),cell.get('representation');op=cell.get('operator');vocab=cell.get('vocabulary_view');L=cell.get('L')
  if group not in groups or op is not None and(type(op)is not str or not op)or vocab not in views or type(L)is not int or L not in s['bounds']:raise ValueError('cell parameters')
  identity=group+(op,vocab,L)
  if identity in identities:raise ValueError('duplicate cell')
  identities.add(identity);group_ops[group].add(op);members=[]
  for qi in cell['question_ids']:
   if type(qi)is not int or not 0<=qi<len(q)or qi in question_owner:raise ValueError('question ownership')
   question_owner[qi]=i;row=q[qi]
   if type(row)is not dict or type(row.get('question_id'))is not int or row['question_id']!=qi or type(row.get('cell_id'))is not int or row['cell_id']!=i or row.get('vocabulary_view')!=vocab:raise ValueError('question frame')
   h=hash_value(row.get('target'))
   if h not in target_hashes or h not in groups[group]:raise ValueError('full target correspondence')
   members.append(h);p=target_hashes[h]['power'];expected=parameters(p['primitive_root'],p['maximal_exponent'],op,L)
   supplied=row.get('parameters')
   if type(supplied)is not dict or any(type(supplied.get(k))is not int for k in ['exponent','L','root_length','copy_units_per_root','initial_copy_run','minimum_block_length','maximum_block_length'])or type(supplied.get('all_copy'))is not bool or supplied!=expected:raise ValueError('unchanged shape parameters')
  if len(members)!=len(set(members))or set(members)!=set(groups[group]):raise ValueError('every target in every cell')
 if len(question_owner)!=len(q):raise ValueError('unowned questions')
 for group,ops in group_ops.items():
  if None not in ops:raise ValueError('missing baseline')
  for h in groups[group]:
   if not set(target_hashes[h]['power']['primitive_root'])<=ops:raise ValueError('missing root operator')
  for op in ops:
   for vocab in views:
    for L in s['bounds']:
     if group+(op,vocab,L)not in identities:raise ValueError('incomplete cell grid')
 for i,item in enumerate(cache):
  if type(item)is not dict or type(item.get('cache_id'))is not int or item['cache_id']!=i or type(item.get('representative_question'))is not int or not 0<=item['representative_question']<len(q):raise ValueError('old cache frame')
  request=q[item['representative_question']];sig=(request['vocabulary_view'],)+signature(request['parameters'])
  if type(item.get('signature'))is not list or item['signature']!=list(sig)or any(type(a)is not type(b)for a,b in zip(item['signature'],sig))or sig in cache_by_sig:raise ValueError('old cache request identity')
  cache_by_sig[sig]=i
  for name in ['neighbor_source_row_ids','non_power_neighbor_source_row_ids']:
   ids=item.get(name)
   if type(ids)is not list or any(type(j)is not int or not 0<=j<len(source)for j in ids)or ids!=sorted(set(ids)):raise ValueError('old neighbor IDs')
  if not set(item['non_power_neighbor_source_row_ids'])<=set(item['neighbor_source_row_ids']):raise ValueError('old nonpower subset')
 for i,row in enumerate(q):
  sig=(row['vocabulary_view'],)+signature(row['parameters']);seen_signatures.add(sig)
  if sig not in cache_by_sig:raise ValueError('missing cache query')
  entry=cache[cache_by_sig[sig]];before=old[i]
  expected=dict(question_id=i,cell_id=row['cell_id'],cache_id=entry['cache_id'],neighbor_count=len(entry['neighbor_source_row_ids']),non_power_neighbor_count=len(entry['non_power_neighbor_source_row_ids']),status='NO_SHAPE_NEIGHBOR'if not entry['neighbor_source_row_ids']else'WEAK_SHAPE_SUPPORTED')
  if type(before)is not dict or any(type(before.get(k))is not int for k in ['question_id','cell_id','cache_id','neighbor_count','non_power_neighbor_count'])or before!=expected:raise ValueError('old question result frame')
 if seen_signatures!=set(cache_by_sig):raise ValueError('extraneous cache query')
 return dict(recorded_TRAIN_references_checked=references,groups=len(groups),resources_by_len=resources_by_len,target_inventory_SHA256=hash_value(targets))
