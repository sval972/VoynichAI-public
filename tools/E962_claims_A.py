import re,hashlib
FIELDS={'KEY_POINTER','TRANSCRIPTION_POINTER','ANSWER_POINTER','OPERATIVE_RULE','AUTHOR_OR_PROVIDER','VERSION','UNCERTAINTY','OTHER'}
SCOPES={'CURRENT_BORG_CONTROL','RELATED_OTHER_RESOURCE','CURRENT_PAGE_GENERAL','UNRESOLVED'}
WANTED=['KEY_POINTER','TRANSCRIPTION_POINTER','ANSWER_POINTER']
def digest(v):return type(v)is str and re.fullmatch('[0-9a-f]{64}',v)is not None
def check(ledger,frames):
 if type(ledger)is not dict or set(ledger)!={'roles','reading_return_SHA256'}or not digest(ledger['reading_return_SHA256'])or type(ledger['roles'])is not dict or set(ledger['roles'])!={'A','B'}or type(frames)is not dict or set(frames)!={'A','B'}:raise ValueError('root')
 rows=[];total=0
 for role in ['A','B']:
  f=frames[role];c=ledger['roles'][role];text=f.get('window')if type(f)is dict else None
  if type(text)is not str or len(text)>16000 or f.get('role')!=role or hashlib.sha256(text.encode('utf8')).hexdigest()!=f.get('window_UTF8_SHA256'):raise ValueError('frame')
  keys={'role','source_window_SHA256','assessable','claims','observations','inferences','unknowns','public_native_text_example_observed'}
  if type(c)is not dict or set(c)!=keys or c['role']!=role or c['source_window_SHA256']!=f['window_UTF8_SHA256']or type(c['assessable'])is not bool or type(c['public_native_text_example_observed'])is not bool or type(c['claims'])is not list or len(c['claims'])>16:raise ValueError('role')
  if c['assessable']and(f.get('record_identity_literals_pass')is not True or f.get('source_window_contract_ready')is not True):raise ValueError('source identity/context')
  for k in ['observations','inferences','unknowns']:
   if type(c[k])is not list or len(c[k])>16 or any(type(x)is not str or not 1<=len(x)<=2000 or any(0xd800<=ord(ch)<=0xdfff for ch in x)for x in c[k]):raise ValueError('notes')
  if not c['assessable']and not c['unknowns']:raise ValueError('unassessed reason')
  qualified={k:[]for k in WANTED};seen=set();words=0
  for i,x in enumerate(c['claims']):
   if type(x)is not dict or set(x)!={'field','scope','literal','start','end','interpretation','confidence'}or x['field']not in FIELDS or x['scope']not in SCOPES or x['confidence']not in ['HIGH','MEDIUM','LOW']:raise ValueError('claim schema')
   lo,hi=x['start'],x['end'];q=x['literal']
   if type(lo)is not int or type(hi)is not int or not 0<=lo<hi<=len(text)or type(q)is not str or not 1<=len(q)<=240 or text[lo:hi]!=q:raise ValueError('span')
   if type(x['interpretation'])is not str or not 1<=len(x['interpretation'])<=2000 or any(0xd800<=ord(c)<=0xdfff for c in x['interpretation']):raise ValueError('interpretation')
   key=x['field'],x['scope'],lo,hi
   if key in seen:raise ValueError('duplicate')
   seen.add(key);words+=len(q.split())
   if x['field']in WANTED:
    if re.fullmatch(r'''(?i)(?:href|src)\s*=\s*(["'])([^"'\r\n<>\x00]{1,220})\1''',q)is None:raise ValueError('quoted attribute literal')
    if x['confidence']=='HIGH'and x['scope']=='CURRENT_BORG_CONTROL':qualified[x['field']].append(i)
  total+=words;rows.append(dict(role=role,assessable=c['assessable'],qualifying_pointer_indices=qualified,literal_words=words,secondary_pointer_prediction_pass=all(qualified[k]for k in WANTED)if c['assessable']else None,public_native_text_example_observed=c['public_native_text_example_observed']))
 if total>25:raise ValueError('global quote cap')
 if frames['A']['window']!=frames['B']['window']or frames['A']['window_UTF8_SHA256']!=frames['B']['window_UTF8_SHA256']:raise ValueError('not one common source')
 agree=all(rows[0][k]==rows[1][k]for k in ['assessable','secondary_pointer_prediction_pass']);quarantine=any(x['public_native_text_example_observed']for x in rows);pred=rows[0]['secondary_pointer_prediction_pass']if agree and not quarantine else None;P1='QUARANTINED_PUBLIC_NATIVE'if quarantine else'CLAIM_GATE_DISAGREEMENT'if not agree else'UNASSESSED_POINTER_CONTEXT'if pred is None else'CONTROL_POINTER_TRIAD_DOCUMENTED_ONLY'if pred else'POINTER_TRIAD_NOT_ESTABLISHED'
 return dict(role_results=rows,global_literal_words=total,role_verdict_agreement=agree,public_native_quarantine=quarantine,secondary_pointer_prediction_pass=pred,P0='NOT_READY_TECHNICAL_GATE'if not agree and not quarantine else'PASS_SCOPED_PROVENANCE',P1=P1,pointers_not_resource_contents_or_data_admission=True,human_semantics_not_independently_certified=True)
