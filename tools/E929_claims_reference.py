"""Scalar/list implementation, no producer import."""
def check(record,text,raised=False):
 if type(text)!=str or type(raised)!=bool:raise ValueError('window/raised')
 title='dibco 2009: document image binarization contest'
 if type(record)!=dict or sorted(record)!=sorted(['kind','claims','observations','inferences','unknowns','contradictions','public_native_example_observed']):raise ValueError('record')
 if record['kind']not in ('DOCUMENTARY_WINDOW','ACCESS_OR_ERROR_ONLY')or type(record['public_native_example_observed'])!=bool or type(record['claims'])!=list or len(record['claims'])>16:raise ValueError('kind/rows')
 for name in ('observations','inferences','unknowns','contradictions'):
  if type(record[name])!=list or len(record[name])>16:raise ValueError('notes')
  for note in record[name]:
   if type(note)!=str or len(note)==0 or len(note)>2000:raise ValueError('note text')
 if record['kind']=='ACCESS_OR_ERROR_ONLY'and len(record['claims'])!=0:raise ValueError('error claims')
 words=0;used=[];identity=False;definitions=[];training=[];others=[];outputs=[]
 for n,row in enumerate(record['claims']):
  if type(row)!=dict or sorted(row)!=sorted(['field','scope','resource_context','literal','start','end','interpretation','confidence','abstraction']):raise ValueError('row')
  f=row['field'];scope=row['scope'];a=row['abstraction'];grade=row['confidence'];lo=row['start'];hi=row['end'];q=row['literal'];context=row['resource_context']
  if f not in ('IDENTITY','GT_DEFINITION','GT_CREATION','GT_UNCERTAINTY','ROLE_TRAIN','ROLE_TEST','ROLE_DEV','VERSION','PUBLICATION_DATE','ISSUE_DATE','CATALOGUE_ISSUED_DATE','TITLE_YEAR','CITATION_YEAR','OUTPUT_DEFINITION','METRIC','OTHER')or scope not in ('SELECTED_STUDY','OTHER_NAMED_RESOURCE','UNRESOLVED')or a not in ('UNKNOWN','INK_PIXELS','LAYOUT_REGIONS','TEXT_LINES','TRANSCRIPTION','OTHER')or grade not in ('HIGH','MEDIUM','LOW'):raise ValueError('enum')
  if type(context)!=str or not 1<=len(context)<=1000 or type(row['interpretation'])!=str or not 1<=len(row['interpretation'])<=2000:raise ValueError('texts')
  if type(lo)!=int or type(hi)!=int or lo<0 or hi<=lo or hi>len(text)or type(q)!=str or not 1<=len(q)<=240 or len(q)!=hi-lo:raise ValueError('offset')
  for j,ch in enumerate(q):
   if text[lo+j]!=ch:raise ValueError('scalar')
  key=(f,scope,lo,hi)
  if key in used:raise ValueError('duplicate')
  used.append(key);words+=len(q.split())
  if f=='OUTPUT_DEFINITION':outputs.append(n)
  if grade!='HIGH':continue
  if scope!='SELECTED_STUDY':
   if f in ('GT_DEFINITION','ROLE_TRAIN'):others.append(n)
  else:
   if f=='IDENTITY'and title in q.casefold():identity=True
   if context!='UNKNOWN':
    if f=='GT_DEFINITION'and a!='UNKNOWN':definitions.append(n)
    if f=='ROLE_TRAIN':training.append(n)
 if words>25:raise ValueError('word count')
 ready=raised is False and record['kind']=='DOCUMENTARY_WINDOW'and identity
 return dict(HIGH_selected_identity=identity,qualifying_selected_GT_claim_indices=definitions,qualifying_selected_TRAIN_claim_indices=training,other_or_unresolved_GT_or_TRAIN_indices=others,output_definition_indices=outputs,literal_words=words,prediction_pass=(len(definitions)>0)if ready else None,
  secondary_TRAIN_prediction_pass=(len(training)>0)if ready else None,P1='NOT_READY_SOURCE_OR_IDENTITY'if not ready else'EXPLICIT_SELECTED_STUDY_GT_DEFINITION'if definitions else'NO_QUALIFYING_STUDY_GT_DEFINITION_IN_WINDOW',human_semantics_not_independently_certified=True,study_TRAIN_not_provider_admission=True,date_role_claim_indices={k:[i for i,row in enumerate(record['claims'])if row['field']==k]for k in ('PUBLICATION_DATE', 'ISSUE_DATE', 'CATALOGUE_ISSUED_DATE', 'TITLE_YEAR', 'CITATION_YEAR')})
