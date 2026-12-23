def check(record,text):
 if type(record)!=dict or set(record)!={'claims','observations','inferences','unknowns','public_native_example_observed'}:raise ValueError('record')
 if type(record['public_native_example_observed'])!=bool or type(record['claims'])!=list or len(record['claims'])>16:raise ValueError('rows')
 for key in ('observations','inferences','unknowns'):
  if type(record[key])!=list or len(record[key])>16:raise ValueError('notes')
  for note in record[key]:
   if type(note)!=str or len(note)==0 or len(note)>2000:raise ValueError('note text')
 words=0;keys=[];identity=False;definitions=[];training=[];others=[]
 for number,row in enumerate(record['claims']):
  if type(row)!=dict or set(row)!={'field','scope','literal','start','end','interpretation','confidence','abstraction'}:raise ValueError('row')
  field=row['field'];scope=row['scope'];confidence=row['confidence'];a=row['abstraction'];lo=row['start'];hi=row['end'];literal=row['literal']
  if field not in ('IDENTITY','GT_DEFINITION','GT_CREATION','GT_UNCERTAINTY','ROLE_TRAIN','ROLE_TEST','ROLE_DEV','VERSION','OTHER')or scope not in ('SELECTED_2016_RELEASE','OTHER_NAMED_RESOURCE','UNRESOLVED')or confidence not in ('HIGH','MEDIUM','LOW')or a not in ('UNKNOWN','INK_PIXELS','LAYOUT_REGIONS','TEXT_LINES','TRANSCRIPTION','OTHER'):raise ValueError('enum')
  if type(lo)!=int or type(hi)!=int or lo<0 or hi<=lo or hi>len(text)or type(literal)!=str or not 1<=len(literal)<=240 or len(literal)!=hi-lo:raise ValueError('offset')
  for k,ch in enumerate(literal):
   if text[lo+k]!=ch:raise ValueError('scalar')
  if type(row['interpretation'])!=str or not 1<=len(row['interpretation'])<=2000:raise ValueError('meaning')
  key=(field,scope,lo,hi)
  if key in keys:raise ValueError('duplicate')
  keys.append(key);words+=len(literal.split())
  if confidence!='HIGH':continue
  if scope!='SELECTED_2016_RELEASE':
   if field=='ROLE_TRAIN':others.append(number)
  else:
   if field=='IDENTITY'and'dibco'in literal.casefold()and'2016'in literal:identity=True
   if field=='GT_DEFINITION'and a=='INK_PIXELS':definitions.append(number)
   if field=='ROLE_TRAIN':training.append(number)
 if words>25:raise ValueError('word count')
 return dict(HIGH_selected_identity=identity,qualifying_selected_GT_claim_indices=definitions,qualifying_selected_TRAIN_claim_indices=training,
  other_or_unresolved_TRAIN_claim_indices=others,literal_words=words,prediction_pass=identity and len(definitions)>0,secondary_TRAIN_prediction_pass=identity and len(training)>0,
  human_semantics_not_independently_certified=True)
