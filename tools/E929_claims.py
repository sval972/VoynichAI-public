"""Find-based spans and study-scoped predicates; no semantic authentication."""
TITLE='DIBCO 2009: document image binarization contest'
def check(c,window,raised=False):
 if type(window)is not str or type(raised)is not bool:raise ValueError('window/raised')
 fields={'IDENTITY','GT_DEFINITION','GT_CREATION','GT_UNCERTAINTY','ROLE_TRAIN','ROLE_TEST','ROLE_DEV','VERSION','PUBLICATION_DATE','ISSUE_DATE','CATALOGUE_ISSUED_DATE','TITLE_YEAR','CITATION_YEAR','OUTPUT_DEFINITION','METRIC','OTHER'}
 scopes={'SELECTED_STUDY','OTHER_NAMED_RESOURCE','UNRESOLVED'};abstractions={'UNKNOWN','INK_PIXELS','LAYOUT_REGIONS','TEXT_LINES','TRANSCRIPTION','OTHER'}
 if type(c)is not dict or set(c)!={'kind','claims','observations','inferences','unknowns','contradictions','public_native_example_observed'}or c['kind']not in ['DOCUMENTARY_WINDOW','ACCESS_OR_ERROR_ONLY']:raise ValueError('schema/kind')
 if type(c['public_native_example_observed'])is not bool or type(c['claims'])is not list or len(c['claims'])>16:raise ValueError('cap/flag')
 for k in ['observations','inferences','unknowns','contradictions']:
  if type(c[k])is not list or len(c[k])>16 or any(type(v)is not str or not 0<len(v)<=2000 for v in c[k]):raise ValueError('notes')
 if c['kind']=='ACCESS_OR_ERROR_ONLY'and c['claims']:raise ValueError('error claims')
 seen=set();words=0;identity=False;gt=[];train=[];other=[];outputs=[]
 for number,x in enumerate(c['claims']):
  if type(x)is not dict or set(x)!={'field','scope','resource_context','literal','start','end','interpretation','confidence','abstraction'}:raise ValueError('row')
  if x['field']not in fields or x['scope']not in scopes or x['abstraction']not in abstractions or x['confidence']not in ['HIGH','MEDIUM','LOW']:raise ValueError('enum')
  for k,cap in [('resource_context',1000),('interpretation',2000)]:
   if type(x[k])is not str or not 0<len(x[k])<=cap:raise ValueError('context/meaning')
  s,e=x['start'],x['end'];q=x['literal']
  if type(s)is not int or type(e)is not int or not 0<=s<e<=len(window)or type(q)is not str or not 0<len(q)<=240 or len(q)!=e-s or window.find(q,s,e)!=s:raise ValueError('span')
  key=(x['field'],x['scope'],s,e)
  if key in seen:raise ValueError('duplicate')
  seen.add(key);words+=len(q.split())
  if x['field']=='OUTPUT_DEFINITION':outputs.append(number)
  if x['confidence']=='HIGH':
   if x['scope']=='SELECTED_STUDY':
    if x['field']=='IDENTITY'and TITLE.casefold()in q.casefold():identity=True
    if x['resource_context']!='UNKNOWN':
     if x['field']=='GT_DEFINITION'and x['abstraction']!='UNKNOWN':gt.append(number)
     if x['field']=='ROLE_TRAIN':train.append(number)
   elif x['field']in ['GT_DEFINITION','ROLE_TRAIN']:other.append(number)
 if words>25:raise ValueError('quote budget')
 ready=not raised and c['kind']=='DOCUMENTARY_WINDOW'and identity
 return dict(HIGH_selected_identity=identity,qualifying_selected_GT_claim_indices=gt,qualifying_selected_TRAIN_claim_indices=train,other_or_unresolved_GT_or_TRAIN_indices=other,output_definition_indices=outputs,literal_words=words,
  prediction_pass=bool(gt)if ready else None,secondary_TRAIN_prediction_pass=bool(train)if ready else None,P1='NOT_READY_SOURCE_OR_IDENTITY'if not ready else'EXPLICIT_SELECTED_STUDY_GT_DEFINITION'if gt else'NO_QUALIFYING_STUDY_GT_DEFINITION_IN_WINDOW',human_semantics_not_independently_certified=True,study_TRAIN_not_provider_admission=True,date_role_claim_indices={k:[i for i,row in enumerate(c['claims'])if row['field']==k]for k in ('PUBLICATION_DATE', 'ISSUE_DATE', 'CATALOGUE_ISSUED_DATE', 'TITLE_YEAR', 'CITATION_YEAR')})
