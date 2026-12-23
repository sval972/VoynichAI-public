import hashlib
def hform(x):return type(x)==str and len(x)==64 and all(c in '0123456789abcdef'for c in x)
def countwords(s):
 n=0;inside=False
 for c in s:
  if c.isspace():inside=False
  elif not inside:n+=1;inside=True
 return n
def attribute(s):
 a,eq,b=s.partition('=')
 if eq!='='or a!=a.lstrip()or a.strip().lower()not in ['href','src']:return False
 b=b.lstrip()
 if len(b)<3 or b[0]not in ['"',"'"]or b[-1]!=b[0]or len(b[1:-1])not in range(1,221):return False
 return all(c not in ['"',"'",'\r','\n','<','>','\x00']for c in b[1:-1])
def check(ledger,frames):
 if type(ledger)!=dict or sorted(ledger)!=['reading_return_SHA256','roles']or not hform(ledger['reading_return_SHA256'])or type(ledger['roles'])!=dict or sorted(ledger['roles'])!=['A','B']or type(frames)!=dict or sorted(frames)!=['A','B']:raise ValueError('ledger')
 kinds=['KEY_POINTER','TRANSCRIPTION_POINTER','ANSWER_POINTER'];out=[];total=0
 for role in ('A','B'):
  f=frames[role];v=ledger['roles'][role]
  if type(f)!=dict or type(f.get('window'))!=str or len(f['window'])>16000 or f.get('role')!=role:raise ValueError('frame')
  text=f['window'];sha=hashlib.sha256(text.encode('utf8')).hexdigest()
  if f.get('window_UTF8_SHA256')!=sha:raise ValueError('hash')
  if type(v)!=dict or sorted(v)!=['assessable','claims','inferences','observations','public_native_text_example_observed','role','source_window_SHA256','unknowns']or v['role']!=role or v['source_window_SHA256']!=sha or type(v['assessable'])!=bool or type(v['public_native_text_example_observed'])!=bool or type(v['claims'])!=list or len(v['claims'])>16:raise ValueError('record')
  if v['assessable']and(f.get('record_identity_literals_pass')is not True or f.get('source_window_contract_ready')is not True):raise ValueError('identity')
  for name in ['observations','inferences','unknowns']:
   if type(v[name])!=list or len(v[name])>16:raise ValueError('notes')
   for note in v[name]:
    if type(note)!=str or len(note)not in range(1,2001)or any(55296<=ord(c)<=57343 for c in note):raise ValueError('note')
  if not v['assessable']and not v['unknowns']:raise ValueError('reason')
  qualified={name:[]for name in kinds};words=0;seen=[]
  for i,c in enumerate(v['claims']):
   if type(c)!=dict or sorted(c)!=['confidence','end','field','interpretation','literal','scope','start']:raise ValueError('claim fields')
   if c['field']not in kinds+['OPERATIVE_RULE','AUTHOR_OR_PROVIDER','VERSION','UNCERTAINTY','OTHER']or c['scope']not in ['CURRENT_BORG_CONTROL','RELATED_OTHER_RESOURCE','CURRENT_PAGE_GENERAL','UNRESOLVED']or c['confidence']not in ['HIGH','MEDIUM','LOW']:raise ValueError('enum')
   lo,hi=c['start'],c['end'];q=c['literal']
   if type(lo)!=int or type(hi)!=int or lo<0 or hi<=lo or hi>len(text)or type(q)!=str or len(q)not in range(1,241)or hi-lo!=len(q):raise ValueError('span')
   for j,ch in enumerate(q):
    if text[lo+j]!=ch:raise ValueError('literal')
   if type(c['interpretation'])!=str or len(c['interpretation'])not in range(1,2001)or any(55296<=ord(x)<=57343 for x in c['interpretation']):raise ValueError('interpretation')
   key=(c['field'],c['scope'],lo,hi)
   if key in seen:raise ValueError('duplicate')
   seen.append(key);words+=countwords(q)
   if c['field']in kinds:
    if not attribute(q):raise ValueError('quoted href/src')
    if c['confidence']=='HIGH'and c['scope']=='CURRENT_BORG_CONTROL':qualified[c['field']].append(i)
  total+=words;out.append({'role':role,'assessable':v['assessable'],'qualifying_pointer_indices':qualified,'literal_words':words,'secondary_pointer_prediction_pass':all(qualified[k]for k in kinds)if v['assessable']else None,'public_native_text_example_observed':v['public_native_text_example_observed']})
 if total>25:raise ValueError('quote count')
 if frames['A']['window']!=frames['B']['window']or frames['A']['window_UTF8_SHA256']!=frames['B']['window_UTF8_SHA256']:raise ValueError('common window')
 agree=True
 for name in ['assessable','secondary_pointer_prediction_pass']:
  if out[0][name]!=out[1][name]:agree=False
 quarantine=out[0]['public_native_text_example_observed']or out[1]['public_native_text_example_observed'];pred=out[0]['secondary_pointer_prediction_pass']if agree and not quarantine else None
 tag='QUARANTINED_PUBLIC_NATIVE'if quarantine else'CLAIM_GATE_DISAGREEMENT'if not agree else'UNASSESSED_POINTER_CONTEXT'if pred is None else'CONTROL_POINTER_TRIAD_DOCUMENTED_ONLY'if pred else'POINTER_TRIAD_NOT_ESTABLISHED'
 return dict(role_results=out,global_literal_words=total,role_verdict_agreement=agree,public_native_quarantine=quarantine,secondary_pointer_prediction_pass=pred,P0='NOT_READY_TECHNICAL_GATE'if not agree and not quarantine else'PASS_SCOPED_PROVENANCE',P1=tag,pointers_not_resource_contents_or_data_admission=True,human_semantics_not_independently_certified=True)
