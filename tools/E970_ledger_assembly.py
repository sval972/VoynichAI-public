import copy,hashlib
def assemble(decisions,frames,reading_hash):
 keys={'assessable','claims','observations','inferences','unknowns','public_native_text_example_observed'}
 if type(decisions)is not dict or set(decisions)!=keys or type(decisions['claims'])is not list or type(frames)is not dict or set(frames)!={'A','B'}:raise ValueError('decision schema')
 a,b=frames['A'],frames['B']
 if a['window']!=b['window']or a['window_UTF8_SHA256']!=b['window_UTF8_SHA256']or hashlib.sha256(a['window'].encode('utf8')).hexdigest()!=a['window_UTF8_SHA256']:raise ValueError('one common window')
 if type(reading_hash)is not str or len(reading_hash)!=64 or any(c not in '0123456789abcdef'for c in reading_hash):raise ValueError('reading hash')
 made=[];words=0
 for claim in decisions['claims']:
  fields={'field','scope','literal','interpretation','confidence'}
  if type(claim)is not dict or set(claim)not in [fields,fields|{'literal_start'}]or type(claim['literal'])is not str or not claim['literal']:raise ValueError('claim schema')
  q=claim['literal'];text=a['window']
  if 'literal_start'in claim:
   lo=claim['literal_start']
   if type(lo)is not int or not 0<=lo<len(text)or text[lo:lo+len(q)]!=q:raise ValueError('explicit literal span')
  else:
   if text.count(q)!=1:raise ValueError('unique literal or explicit span')
   lo=text.index(q)
  made.append(dict({k:claim[k]for k in fields},start=lo,end=lo+len(q)));words+=len(q.split())
 if 2*words>25:raise ValueError('both-role quote cap')
 roles={}
 for role in ['A','B']:
  if frames[role]['role']!=role:raise ValueError('frame role')
  roles[role]=dict(role=role,source_window_SHA256=frames[role]['window_UTF8_SHA256'],claims=copy.deepcopy(made),**{k:copy.deepcopy(decisions[k])for k in keys-{'claims'}})
 return dict(roles=roles,reading_return_SHA256=reading_hash)
