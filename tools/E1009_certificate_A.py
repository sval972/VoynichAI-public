from collections import defaultdict
KINDS=['classification','pair','group'];REASONS=['DIRECTORY','UNSAFE_PATH','SYMLINK','SPECIAL_FILE','UNSUPPORTED_METHOD','UNICODE_PATH_EXTRA','LITERAL_SCHEMA']
def key(v,n):
 if type(v)is not list or len(v)!=n or any(type(s)is not str or not 1<=len(s)<=1024 or s in ['.','..']or any(c in '/\\:'or ord(c)<32 or ord(c)==127 for c in s)for s in v):raise ValueError('literal key components')
 return tuple(v)
def sortkey(k):return tuple(s.encode('utf8')for s in k)
def certify(rows,profile):
 phase=0;counts=dict.fromkeys(KINDS,0);source_counts=[0,0];last_slot=0;maps=[defaultdict(list),defaultdict(list)];pairs=[];groups=defaultdict(list);pair_keys=[];group_keys=[]
 for r in rows:
  typ=r['record_type'];p=KINDS.index(typ)
  if p<phase:raise ValueError('phase order')
  phase=p;counts[typ]+=1
  if typ=='classification':
   if set(r)!={'record_type','slot','index','kind','reasons','key'}or type(r['slot'])is not int or r['slot']not in [0,1]or r['slot']<last_slot or type(r['index'])is not int or r['index']!=source_counts[r['slot']]:raise ValueError('classification indices/schema')
   slot=r['slot'];last_slot=slot;source_counts[slot]+=1
   if r['kind']not in ['candidate','directory','other']or type(r['reasons'])is not list or any(type(x)is not str or x not in REASONS for x in r['reasons']):raise ValueError('classification kind/reasons')
   order=[REASONS.index(s)for s in r['reasons']]
   if order!=sorted(set(order)):raise ValueError('reason order')
   if r['kind']=='candidate':
    if r['reasons']:raise ValueError('candidate reasons')
    k=key(r['key'],3);maps[slot][k].append(r['index'])
   elif r['key']is not None or not r['reasons']or (r['kind']=='directory')!=('DIRECTORY'in r['reasons']):raise ValueError('noncandidate framing')
  elif typ=='pair':
   if set(r)!={'record_type','key','image_indices','stroke_indices','unique_pair'}or type(r['unique_pair'])is not bool:raise ValueError('pair schema')
   k=key(r['key'],3)
   if pair_keys and sortkey(k)<=sortkey(pair_keys[-1]):raise ValueError('pair key order')
   pair_keys.append(k)
   for slot,name in enumerate(['image_indices','stroke_indices']):
    values=r[name]
    if type(values)is not list or any(type(v)is not int or not 0<=v<profile['source_counts'][slot]for v in values)or values!=sorted(set(values))or values!=maps[slot].get(k,[]):raise ValueError('pair candidate crossreference')
   if r['unique_pair']!=(len(r['image_indices'])==len(r['stroke_indices'])==1):raise ValueError('uniqueness flag')
   pairs.append(r);groups[k[:2]].append(r)
  else:
   if set(r)!={'record_type','key','union_keys','image_candidates','stroke_candidates','unique_pairs'}:raise ValueError('group schema')
   k=key(r['key'],2)
   if group_keys and sortkey(k)<=sortkey(group_keys[-1]):raise ValueError('group order')
   group_keys.append(k);entries=groups.get(k,[]);expected=dict(union_keys=len(entries),image_candidates=sum(len(x['image_indices'])for x in entries),stroke_candidates=sum(len(x['stroke_indices'])for x in entries),unique_pairs=sum(x['unique_pair']for x in entries))
   if not entries or any(type(r[name])is not int or r[name]!=v for name,v in expected.items()):raise ValueError('group profile crossreference')
 if counts!=profile['record_counts']or source_counts!=profile['source_counts']or set(pair_keys)!=(set(maps[0])|set(maps[1]))or set(group_keys)!=set(groups):raise ValueError('full certificate coverage')
 return pairs
