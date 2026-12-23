import hashlib,re
FIELDS={'PRIMARY_IDENTITY','PRODUCTION_PROTOCOL','INPUT_CONTRACT','ARTIFACT_LOCATOR','INDEPENDENT_CONTROL','SEMANTIC_EVIDENCE','UNCERTAINTY','OTHER'}
SCOPES={'CURRENT_METHOD','OTHER_RESOURCE','GENERAL','UNRESOLVED'}
def digest(x):return type(x)is str and re.fullmatch('[0-9a-f]{64}',x)is not None
def check(ledger,frames):
 if type(ledger)is not dict or set(ledger)!={'roles','reading_return_SHA256'}or not digest(ledger['reading_return_SHA256'])or type(ledger['roles'])is not dict or set(ledger['roles'])!={'A','B'}or type(frames)is not dict or set(frames)!={'A','B'}:raise ValueError('root')
 rows=[];total=0
 for role in ['A','B']:
  f=frames[role];c=ledger['roles'][role];text=f.get('window')if type(f)is dict else None
  if type(text)is not str or len(text)>16000 or f.get('role')!=role or hashlib.sha256(text.encode()).hexdigest()!=f.get('window_UTF8_SHA256'):raise ValueError('frame')
  if type(c)is not dict or set(c)!={'role','source_window_SHA256','assessable','claims','observations','inferences','unknowns','public_native_text_example_observed'}or c['role']!=role or c['source_window_SHA256']!=f['window_UTF8_SHA256']or type(c['assessable'])is not bool or type(c['public_native_text_example_observed'])is not bool or type(c['claims'])is not list or len(c['claims'])>16:raise ValueError('role')
  if c['assessable']and f.get('record_identity_literals_pass')is not True:raise ValueError('literal identity not ready')
  for k in ['observations','inferences','unknowns']:
   if type(c[k])is not list or len(c[k])>16 or any(type(x)is not str or not 1<=len(x)<=2000 or any(0xd800<=ord(ch)<=0xdfff for ch in x)for x in c[k]):raise ValueError('notes')
  if not c['assessable']and not c['unknowns']:raise ValueError('unassessed reason')
  qualified={k:[]for k in sorted(FIELDS)};seen=set();words=0
  for i,x in enumerate(c['claims']):
   if type(x)is not dict or set(x)!={'field','scope','literal','start','end','interpretation','confidence'}or x['field']not in FIELDS or x['scope']not in SCOPES or x['confidence']not in ['HIGH','MEDIUM','LOW']:raise ValueError('claim schema')
   lo,hi=x['start'],x['end'];q=x['literal']
   if type(lo)is not int or type(hi)is not int or not 0<=lo<hi<=len(text)or type(q)is not str or not 1<=len(q)<=240 or text[lo:hi]!=q:raise ValueError('span')
   if type(x['interpretation'])is not str or not 1<=len(x['interpretation'])<=2000 or any(0xd800<=ord(ch)<=0xdfff for ch in x['interpretation']):raise ValueError('interpretation')
   key=(x['field'],x['scope'],lo,hi)
   if key in seen:raise ValueError('duplicate')
   seen.add(key);words+=len(q.split())
   if x['scope']=='CURRENT_METHOD'and x['confidence']=='HIGH':qualified[x['field']].append(i)
  total+=words
  primary=all(qualified[k]for k in ['PRIMARY_IDENTITY','PRODUCTION_PROTOCOL','INPUT_CONTRACT'])if c['assessable']else None;secondary=all(qualified[k]for k in ['PRIMARY_IDENTITY','ARTIFACT_LOCATOR','INDEPENDENT_CONTROL'])if c['assessable']else None;meaning=bool(primary and secondary and qualified['SEMANTIC_EVIDENCE'])if c['assessable']else None
  rows.append(dict(role=role,assessable=c['assessable'],qualifying_indices=qualified,literal_words=words,prediction_pass=primary,secondary_control_prediction_pass=secondary,semantic_documentary_gate=meaning,public_native_text_example_observed=c['public_native_text_example_observed']))
 if total>25:raise ValueError('global quote cap')
 if frames['A']['window']!=frames['B']['window']or frames['A']['window_UTF8_SHA256']!=frames['B']['window_UTF8_SHA256']:raise ValueError('common window')
 agree=all(rows[0][k]==rows[1][k]for k in ['assessable','prediction_pass','secondary_control_prediction_pass','semantic_documentary_gate']);quarantine=any(x['public_native_text_example_observed']for x in rows);primary=rows[0]['prediction_pass']if agree and not quarantine else None;secondary=rows[0]['secondary_control_prediction_pass']if agree and not quarantine else None;meaning=rows[0]['semantic_documentary_gate']if agree and not quarantine else None
 P1='QUARANTINED_PUBLIC_NATIVE_TEXT'if quarantine else'CLAIM_GATE_DISAGREEMENT'if not agree else'UNASSESSED_SOURCE_IDENTITY_OR_CONTEXT'if primary is None else'HUMAN_SAMPLE_PROTOCOL_DOCUMENTED_ONLY'if primary else'HUMAN_SAMPLE_PROTOCOL_NOT_ESTABLISHED'
 return dict(role_results=rows,global_literal_words=total,role_verdict_agreement=agree,public_native_text_quarantine=quarantine,prediction_pass=primary,secondary_control_prediction_pass=secondary,semantic_documentary_gate=meaning,readiness_conjunction=None if primary is None or secondary is None else primary and secondary,P0='NOT_READY_TECHNICAL_GATE'if not agree and not quarantine else'PASS_SCOPED_PROVENANCE',P1=P1,human_semantics_not_independently_certified=True,no_generator_run_native_or_decoder_admission=True)
