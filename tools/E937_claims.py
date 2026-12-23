def check(c,window):
 fields={'IDENTITY','GT_DEFINITION','GT_CREATION','GT_UNCERTAINTY','ROLE_TRAIN','ROLE_TEST','ROLE_DEV','VERSION','OTHER'}
 scopes={'SELECTED_2016_RELEASE','OTHER_NAMED_RESOURCE','UNRESOLVED'};abstractions={'UNKNOWN','INK_PIXELS','LAYOUT_REGIONS','TEXT_LINES','TRANSCRIPTION','OTHER'}
 if type(c)is not dict or set(c)!={'claims','observations','inferences','unknowns','public_native_example_observed'}:raise ValueError('schema')
 if type(c['public_native_example_observed'])is not bool or type(c['claims'])is not list or len(c['claims'])>16:raise ValueError('cap/flag')
 for k in ['observations','inferences','unknowns']:
  if type(c[k])is not list or len(c[k])>16 or any(type(v)is not str or not 0<len(v)<=2000 for v in c[k]):raise ValueError('notes')
 seen=set();words=0;ident=False;gt=[];train=[];other=[]
 for index,x in enumerate(c['claims']):
  if type(x)is not dict or set(x)!={'field','scope','literal','start','end','interpretation','confidence','abstraction'}:raise ValueError('claim schema')
  if x['field']not in fields or x['scope']not in scopes or x['abstraction']not in abstractions or x['confidence']not in ['HIGH','MEDIUM','LOW']:raise ValueError('enum')
  s,e=x['start'],x['end'];q=x['literal']
  if type(s)is not int or type(e)is not int or not 0<=s<e<=len(window)or type(q)is not str or not 0<len(q)<=240 or len(q)!=e-s or window.find(q,s,e)!=s:raise ValueError('span/literal')
  if type(x['interpretation'])is not str or not 0<len(x['interpretation'])<=2000:raise ValueError('interpretation')
  key=(x['field'],x['scope'],s,e)
  if key in seen:raise ValueError('duplicate')
  seen.add(key);words+=len(q.split())
  if x['confidence']=='HIGH':
   if x['scope']=='SELECTED_2016_RELEASE':
    if x['field']=='IDENTITY'and'dibco'in q.casefold()and'2016'in q:ident=True
    if x['field']=='GT_DEFINITION'and x['abstraction']=='INK_PIXELS':gt.append(index)
    if x['field']=='ROLE_TRAIN':train.append(index)
   elif x['field']=='ROLE_TRAIN':other.append(index)
 if words>25:raise ValueError('literal word cap')
 return dict(HIGH_selected_identity=ident,qualifying_selected_GT_claim_indices=gt,qualifying_selected_TRAIN_claim_indices=train,
  other_or_unresolved_TRAIN_claim_indices=other,literal_words=words,prediction_pass=bool(ident and gt),secondary_TRAIN_prediction_pass=bool(ident and train),
  human_semantics_not_independently_certified=True)
