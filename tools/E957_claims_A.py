import re,hashlib
FIELDS={'ANNOTATION_MEANING','ANNOTATION_CONSTRUCTION','ANNOTATION_UNCERTAINTY','ROLE_TRAIN','ROLE_TEST','ROLE_DEV','VERSION','OTHER'}
SCOPES={'CURRENT_HORAE_ANNOTATIONS','CURRENT_RECORD_GENERAL','OTHER_NAMED_RESOURCE','UNRESOLVED'}
ABSTRACTIONS={'UNKNOWN','PHYSICAL_PARAGRAPHS','LAYOUT_REGIONS','TEXT_LINES','TRANSCRIPTION','OTHER'}
def digest(s):return type(s)is str and re.fullmatch('[0-9a-f]{64}',s)is not None
def check(ledger,frames):
 if type(ledger)is not dict or set(ledger)!={'roles','reading_return_SHA256'}or not digest(ledger['reading_return_SHA256'])or type(ledger['roles'])is not dict or set(ledger['roles'])!={'A','B'}or type(frames)is not dict or set(frames)!={'A','B'}:raise ValueError('root')
 results=[];total=0
 for role in ['A','B']:
  c=ledger['roles'][role];f=frames[role];window=f.get('window')if type(f)is dict else None
  if type(window)is not str or len(window)>16000 or any(0xd800<=ord(ch)<=0xdfff for ch in window)or f.get('role')!=role or hashlib.sha256(window.encode()).hexdigest()!=f.get('window_UTF8_SHA256'):raise ValueError('frame')
  if type(c)is not dict or set(c)!={'role','source_window_SHA256','assessable','claims','observations','inferences','unknowns','public_native_text_example_observed'}or c['role']!=role or c['source_window_SHA256']!=f['window_UTF8_SHA256']or not digest(c['source_window_SHA256'])or type(c['assessable'])is not bool or type(c['public_native_text_example_observed'])is not bool or type(c['claims'])is not list or len(c['claims'])>16:raise ValueError('role record')
  if c['assessable']and f.get('record_identity_literals_pass')is not True:raise ValueError('identity not established')
  for k in ['observations','inferences','unknowns']:
   if type(c[k])is not list or len(c[k])>16 or any(type(v)is not str or not 0<len(v)<=2000 or any(0xd800<=ord(ch)<=0xdfff for ch in v)for v in c[k]):raise ValueError('notes')
  if not c['assessable']and not c['unknowns']:raise ValueError('unassessable explanation')
  seen=set();words=0;gt=[];train=[];creation=[];uncertainty=[];othertrain=[]
  for index,x in enumerate(c['claims']):
   if type(x)is not dict or set(x)!={'field','scope','literal','start','end','interpretation','confidence','abstraction'}:raise ValueError('claim')
   if x['field']not in FIELDS or x['scope']not in SCOPES or x['abstraction']not in ABSTRACTIONS or x['confidence']not in ['HIGH','MEDIUM','LOW']:raise ValueError('enum')
   lo,hi=x['start'],x['end'];q=x['literal']
   if type(lo)is not int or type(hi)is not int or not 0<=lo<hi<=len(window)or type(q)is not str or not 0<len(q)<=240 or len(q)!=hi-lo or window.find(q,lo,hi)!=lo:raise ValueError('span')
   if type(x['interpretation'])is not str or not 0<len(x['interpretation'])<=2000 or any(0xd800<=ord(ch)<=0xdfff for ch in x['interpretation']):raise ValueError('interpretation')
   key=(x['field'],x['scope'],lo,hi)
   if key in seen:raise ValueError('duplicate')
   seen.add(key);words+=len(q.split())
   if x['confidence']=='HIGH':
    if x['scope']=='CURRENT_HORAE_ANNOTATIONS':
     if x['field']=='ANNOTATION_MEANING'and x['abstraction']=='PHYSICAL_PARAGRAPHS':gt.append(index)
     if x['field']=='ROLE_TRAIN':train.append(index)
     if x['field']=='ANNOTATION_CONSTRUCTION':creation.append(index)
     if x['field']=='ANNOTATION_UNCERTAINTY':uncertainty.append(index)
    elif x['field']=='ROLE_TRAIN':othertrain.append(index)
  total+=words
  results.append(dict(role=role,assessable=c['assessable'],source_window_SHA256=c['source_window_SHA256'],qualifying_paragraph_indices=gt,qualifying_TRAIN_indices=train,qualifying_creation_indices=creation,qualifying_uncertainty_indices=uncertainty,other_general_unresolved_TRAIN_indices=othertrain,literal_words=words,prediction_pass=bool(gt)if c['assessable']else None,secondary_TRAIN_prediction_pass=bool(train)if c['assessable']else None,public_native_text_example_observed=c['public_native_text_example_observed']))
 if total>25:raise ValueError('global quote cap')
 x,y=results;agree=all(x[k]==y[k]for k in ['assessable','prediction_pass','secondary_TRAIN_prediction_pass']);quarantine=any(x['public_native_text_example_observed']for x in results);primary=x['prediction_pass']if agree and not quarantine else None;secondary=x['secondary_TRAIN_prediction_pass']if agree and not quarantine else None
 P1='QUARANTINED_PUBLIC_NATIVE_TEXT'if quarantine else'CLAIM_VIEW_READINESS_DISAGREEMENT'if not agree else'UNASSESSED_RECORD_MEANING_OR_IDENTITY'if primary is None else'PARAGRAPH_REFERENCE_AND_TRAIN_DOCUMENTED_ONLY'if primary and secondary else'PARAGRAPH_REFERENCE_ONLY_TRAIN_NOT_ESTABLISHED'if primary else'PARAGRAPH_REFERENCE_READINESS_NOT_ESTABLISHED'
 return dict(role_results=results,global_literal_words=total,role_verdict_agreement=agree,public_native_text_quarantine=quarantine,prediction_pass=primary,secondary_TRAIN_prediction_pass=secondary,readiness_conjunction=None if primary is None or secondary is None else primary and secondary,P0='NOT_READY_TECHNICAL_GATE'if not agree and not quarantine else'PASS_SCOPED_PROVENANCE',P1=P1,human_semantics_not_independently_certified=True,documentary_claims_not_independent_boundary_truth_or_data_admission=True)
