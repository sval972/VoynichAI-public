"""One human annotation reused in two construction-role records, never two witnesses."""
import copy,hashlib
def assemble(decisions,frames,reading_hash):
 keys={'assessable','claims','observations','inferences','unknowns','public_native_text_example_observed'}
 if type(decisions)is not dict or set(decisions)!=keys or type(frames)is not dict or set(frames)!={'A','B'}:raise ValueError('decision schema')
 a,b=frames['A'],frames['B']
 if a['window']!=b['window']or a['window_UTF8_SHA256']!=b['window_UTF8_SHA256']:raise ValueError('not one common source window')
 if type(reading_hash)is not str or len(reading_hash)!=64 or any(ch not in '0123456789abcdef'for ch in reading_hash):raise ValueError('reading hash')
 window=a['window'];made=[];words=0
 if hashlib.sha256(window.encode('utf8')).hexdigest()!=a['window_UTF8_SHA256']or type(decisions['claims'])is not list:raise ValueError('frame/hash')
 for claim in decisions['claims']:
  fields={'field','scope','literal','interpretation','confidence','abstraction'}
  if type(claim)is not dict or set(claim)not in [fields,fields|{'literal_start'}]:raise ValueError('claim schema')
  q=claim['literal']
  if type(q)is not str or not q:raise ValueError('literal type')
  if 'literal_start'in claim:
   lo=claim['literal_start']
   if type(lo)is not int or not 0<=lo<len(window)or window[lo:lo+len(q)]!=q:raise ValueError('explicit span')
  else:
   if window.count(q)!=1:raise ValueError('unique literal or explicit span required')
   lo=window.index(q)
  x={k:claim[k]for k in fields};made.append(dict(x,start=lo,end=lo+len(q)));words+=len(q.split())
 if 2*words>25:raise ValueError('both program-role quote cap')
 roles={}
 for role in ['A','B']:
  if frames[role]['role']!=role:raise ValueError('role')
  notes={k:copy.deepcopy(decisions[k])for k in keys-{'claims'}}
  roles[role]=dict(role=role,source_window_SHA256=frames[role]['window_UTF8_SHA256'],claims=copy.deepcopy(made),**notes)
 return dict(roles=roles,reading_return_SHA256=reading_hash)
