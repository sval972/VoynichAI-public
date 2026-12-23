import hashlib
def shaform(v):return type(v)==str and len(v)==64 and all(c in '0123456789abcdef'for c in v)
def word_count(text):
 count=0;inside=False
 for ch in text:
  if ch.isspace():inside=False
  elif not inside:count+=1;inside=True
 return count

def check(ledger,frames):
 if type(ledger)!=dict or sorted(ledger)!=['reading_return_SHA256','roles']or not shaform(ledger['reading_return_SHA256'])or type(ledger['roles'])!=dict or sorted(ledger['roles'])!=['A','B']or type(frames)!=dict or sorted(frames)!=['A','B']:raise ValueError('ledger')
 result=[];allwords=0
 for role in ('A','B'):
  value=ledger['roles'][role];frame=frames[role]
  if type(frame)!=dict or type(frame.get('window'))!=str or len(frame['window'])>16000 or frame.get('role')!=role:raise ValueError('frame')
  text=frame['window']
  for ch in text:
   if 55296<=ord(ch)<=57343:raise ValueError('scalar')
  h=hashlib.sha256(text.encode('utf8')).hexdigest()
  if frame.get('window_UTF8_SHA256')!=h:raise ValueError('windowhash')
  keys=['role','source_window_SHA256','assessable','claims','observations','inferences','unknowns','public_native_text_example_observed']
  if type(value)!=dict or set(value)!=set(keys)or value['role']!=role or not shaform(value['source_window_SHA256'])or value['source_window_SHA256']!=h or type(value['assessable'])!=bool or type(value['public_native_text_example_observed'])!=bool or type(value['claims'])!=list or len(value['claims'])>16:raise ValueError('record')
  if value['assessable']and frame.get('record_identity_literals_pass')is not True:raise ValueError('identity not established')
  for field in ('observations','inferences','unknowns'):
   if type(value[field])!=list or len(value[field])>16:raise ValueError('notes')
   for note in value[field]:
    if type(note)!=str or not 1<=len(note)<=2000 or any(55296<=ord(c)<=57343 for c in note):raise ValueError('note')
  if value['assessable']is False and len(value['unknowns'])==0:raise ValueError('explain')
  seen=[];words=0;definitions=[];training=[];creation=[];uncertain=[];other=[]
  for i,row in enumerate(value['claims']):
   if type(row)!=dict or set(row)!=set(['field','scope','literal','start','end','interpretation','confidence','abstraction']):raise ValueError('claim')
   kind=row['field'];scope=row['scope'];confidence=row['confidence'];abstraction=row['abstraction']
   if kind not in ('ANNOTATION_MEANING','ANNOTATION_CONSTRUCTION','ANNOTATION_UNCERTAINTY','ROLE_TRAIN','ROLE_TEST','ROLE_DEV','VERSION','OTHER')or scope not in ('CURRENT_HORAE_ANNOTATIONS','CURRENT_RECORD_GENERAL','OTHER_NAMED_RESOURCE','UNRESOLVED')or confidence not in ('HIGH','MEDIUM','LOW')or abstraction not in ('UNKNOWN','PHYSICAL_PARAGRAPHS','LAYOUT_REGIONS','TEXT_LINES','TRANSCRIPTION','OTHER'):raise ValueError('enum')
   lo=row['start'];hi=row['end'];literal=row['literal']
   if type(lo)!=int or type(hi)!=int or lo<0 or hi<=lo or hi>len(text)or type(literal)!=str or not 1<=len(literal)<=240 or len(literal)!=hi-lo:raise ValueError('span')
   for n,ch in enumerate(literal):
    if text[lo+n]!=ch:raise ValueError('literal')
   meaning=row['interpretation']
   if type(meaning)!=str or not 1<=len(meaning)<=2000 or any(55296<=ord(c)<=57343 for c in meaning):raise ValueError('meaning')
   key=(kind,scope,lo,hi)
   if key in seen:raise ValueError('duplicate')
   seen.append(key);words+=word_count(literal)
   if confidence!='HIGH':continue
   if scope!='CURRENT_HORAE_ANNOTATIONS':
    if kind=='ROLE_TRAIN':other.append(i)
   else:
    if kind=='ANNOTATION_MEANING'and abstraction=='PHYSICAL_PARAGRAPHS':definitions.append(i)
    if kind=='ROLE_TRAIN':training.append(i)
    if kind=='ANNOTATION_CONSTRUCTION':creation.append(i)
    if kind=='ANNOTATION_UNCERTAINTY':uncertain.append(i)
  allwords+=words
  result.append(dict(role=role,assessable=value['assessable'],source_window_SHA256=h,qualifying_paragraph_indices=definitions,qualifying_TRAIN_indices=training,qualifying_creation_indices=creation,qualifying_uncertainty_indices=uncertain,other_general_unresolved_TRAIN_indices=other,literal_words=words,prediction_pass=len(definitions)>0 if value['assessable']else None,secondary_TRAIN_prediction_pass=len(training)>0 if value['assessable']else None,public_native_text_example_observed=value['public_native_text_example_observed']))
 if allwords>25:raise ValueError('quote budget')
 agreement=True
 for field in ('assessable','prediction_pass','secondary_TRAIN_prediction_pass'):
  if result[0][field]!=result[1][field]:agreement=False
 quarantine=result[0]['public_native_text_example_observed']or result[1]['public_native_text_example_observed'];primary=None;secondary=None
 if agreement and not quarantine:primary=result[0]['prediction_pass'];secondary=result[0]['secondary_TRAIN_prediction_pass']
 if quarantine:tag='QUARANTINED_PUBLIC_NATIVE_TEXT'
 elif not agreement:tag='CLAIM_VIEW_READINESS_DISAGREEMENT'
 elif primary is None:tag='UNASSESSED_RECORD_MEANING_OR_IDENTITY'
 elif primary and secondary:tag='PARAGRAPH_REFERENCE_AND_TRAIN_DOCUMENTED_ONLY'
 elif primary:tag='PARAGRAPH_REFERENCE_ONLY_TRAIN_NOT_ESTABLISHED'
 else:tag='PARAGRAPH_REFERENCE_READINESS_NOT_ESTABLISHED'
 conjunction=None
 if primary is not None and secondary is not None:conjunction=primary and secondary
 return dict(role_results=result,global_literal_words=allwords,role_verdict_agreement=agreement,public_native_text_quarantine=quarantine,prediction_pass=primary,secondary_TRAIN_prediction_pass=secondary,readiness_conjunction=conjunction,P0='NOT_READY_TECHNICAL_GATE'if agreement is False and quarantine is False else'PASS_SCOPED_PROVENANCE',P1=tag,human_semantics_not_independently_certified=True,documentary_claims_not_independent_boundary_truth_or_data_admission=True)
