import hashlib
from tools.E896_common import local
from tools.E991_input_B import strict,unpack
from tools.E997_input_B import read_all as read_text
from tools.E998_input_contract import text_spec

def read_all(s):
 model,keys,frames=read_text(text_spec(s));d=s['inputs']['macro_B'];raw=local(d['path']).read_bytes();body,members,padding=unpack(raw,s['decoded_cap']);records=[];cursor=0
 while cursor<len(body):
  end=body.find(b'\n',cursor)
  if end<0 or end+1-cursor>s['line_cap']or len(records)>=s['record_cap']:raise ValueError('macro complete frame')
  records.append(strict(body[cursor:end+1]));cursor=end+1
 prefixes=sorted(set(['']+[r['v']for r in model['rules']]));rules=[{'id':'ID','u':'','v':'','w':''}]+model['rules'];result=[];counts=[0,0];last=None
 if len(prefixes)!=s['expected']['pending_states']or len(records)!=s['expected']['macro_rows']:raise ValueError('complete cache size')
 for record in records:
  if type(record)!=dict or sorted(record)!=['emitted_labels','key','next_pending','pending','rule','word']:raise ValueError('macro fields')
  for name in ['key','next_pending','pending','rule','word']:
   if type(record[name])!=int:raise ValueError('integer ID')
  key=record['key'];source=record['pending'];target=record['next_pending'];wordid=record['word'];ruleid=record['rule'];letters=record['emitted_labels']
  for value,bound in [(key,2),(source,len(prefixes)),(target,len(prefixes)),(wordid,len(model['words'])),(ruleid,len(rules))]:
   if value<0 or value>=bound:raise ValueError('macro source index')
  if type(letters)!=list or len(letters)>32768 or any(type(c)!=int or c<0 or c>=len(keys[0])for c in letters):raise ValueError('macro label sequence')
  r=rules[ruleid];word=model['words'][wordid];p=prefixes[source];cut=len(word)-len(r['u'])
  if cut<len(p)or word[:len(p)]!=p or word[cut:]!=r['u']or prefixes[target]!=r['v']:raise ValueError('macro source equation')
  literal=word[len(p):cut]+r['w'];decoded=''.join(model['plaintext_alphabet'][keys[key][c]]for c in letters)
  if literal!=decoded or len(decoded)==0 and not(p and not r['v']):raise ValueError('macro emitted equation/rank')
  row=(key,source,wordid,ruleid,target,tuple(letters))
  if last is not None and not last<row:raise ValueError('strict original row order')
  result.append(row);last=row;counts[key]+=1
 if counts!=s['expected']['macro_edges_by_key']:raise ValueError('macro complete partition')
 frames['macro']={'raw_bytes':len(raw),'raw_SHA256':hashlib.sha256(raw).hexdigest(),'decoded_bytes':len(body),'decoded_SHA256':hashlib.sha256(body).hexdigest(),'records':len(records)};return model,keys,frames,prefixes,result
