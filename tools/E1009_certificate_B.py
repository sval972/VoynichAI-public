def literal(v,size):
 if type(v)!=list or len(v)!=size:raise ValueError('key arity')
 for s in v:
  if type(s)!=str or len(s)<1 or len(s)>1024 or s in ('.','..'):raise ValueError('key text')
  if any(c in ('/','\\',':')or ord(c)<32 or ord(c)==127 for c in s):raise ValueError('key characters')
 return tuple(v)
def order(k):return tuple(s.encode('utf8')for s in k)
def certify(rows,profile):
 phases=('classification','pair','group');seen=[0,0,0];phase=0;indices=[0,0];last_slot=0;candidates=[];pairs=[];group_records=[]
 reasons=('DIRECTORY','UNSAFE_PATH','SYMLINK','SPECIAL_FILE','UNSUPPORTED_METHOD','UNICODE_PATH_EXTRA','LITERAL_SCHEMA')
 for r in rows:
  n=phases.index(r['record_type'])
  if n<phase:raise ValueError('phase regression')
  phase=n;seen[n]+=1
  if n==0:
   if sorted(r)!=sorted(['record_type','slot','index','kind','reasons','key']):raise ValueError('classification fields')
   s=r['slot']
   if type(s)!=int or s not in (0,1)or s<last_slot or type(r['index'])!=int or r['index']!=indices[s]:raise ValueError('source ordinal')
   last_slot=s;indices[s]+=1
   if type(r['kind'])!=str or r['kind']not in ('candidate','directory','other')or type(r['reasons'])!=list:raise ValueError('classification types')
   positions=[]
   for reason in r['reasons']:
    if type(reason)!=str or reason not in reasons:raise ValueError('reason')
    pos=reasons.index(reason)
    if positions and pos<=positions[-1]:raise ValueError('reason ordering')
    positions.append(pos)
   if r['kind']=='candidate':
    if positions:raise ValueError('candidate refused')
    candidates.append((literal(r['key'],3),s,r['index']))
   else:
    if r['key']is not None or not positions or (r['kind']=='directory')!=(0 in positions):raise ValueError('noncandidate')
  elif n==1:
   if sorted(r)!=sorted(['record_type','key','image_indices','stroke_indices','unique_pair'])or type(r['unique_pair'])!=bool:raise ValueError('pair record')
   k=literal(r['key'],3)
   if pairs and order(k)<=order(tuple(pairs[-1]['key'])):raise ValueError('pair order')
   for slot,field in [(0,'image_indices'),(1,'stroke_indices')]:
    arr=r[field]
    if type(arr)!=list:raise ValueError('indices type')
    previous=-1
    for i in arr:
     if type(i)!=int or i<=previous or i>=profile['source_counts'][slot]:raise ValueError('index bounds/order')
     previous=i
   if r['unique_pair']!=(len(r['image_indices'])==1 and len(r['stroke_indices'])==1):raise ValueError('pair flag')
   pairs.append(r)
  else:
   if sorted(r)!=sorted(['record_type','key','union_keys','image_candidates','stroke_candidates','unique_pairs']):raise ValueError('group fields')
   k=literal(r['key'],2)
   if group_records and order(k)<=order(tuple(group_records[-1]['key'])):raise ValueError('group order')
   if any(type(r[f])!=int or r[f]<0 for f in ['union_keys','image_candidates','stroke_candidates','unique_pairs']):raise ValueError('group count types')
   group_records.append(r)
 if seen!=[profile['record_counts'][p]for p in phases]or indices!=profile['source_counts']:raise ValueError('complete source counts')
 candidates.sort(key=lambda t:(order(t[0]),t[1],t[2]));i=0
 for r in pairs:
  k=tuple(r['key']);found=[[],[]]
  while i<len(candidates)and candidates[i][0]==k:
   found[candidates[i][1]].append(candidates[i][2]);i+=1
  if found!=[r['image_indices'],r['stroke_indices']]or not(found[0]or found[1]):raise ValueError('complete candidate correspondence')
 if i!=len(candidates):raise ValueError('unpaired candidate suffix')
 profiles=[];i=0
 while i<len(pairs):
  k=pairs[i]['key'][:2];j=i;ni=ns=np=0
  while j<len(pairs)and pairs[j]['key'][:2]==k:
   ni+=len(pairs[j]['image_indices']);ns+=len(pairs[j]['stroke_indices']);np+=int(pairs[j]['unique_pair']);j+=1
  profiles.append(dict(record_type='group',key=k,union_keys=j-i,image_candidates=ni,stroke_candidates=ns,unique_pairs=np));i=j
 if profiles!=group_records:raise ValueError('complete group profiles')
 return pairs
