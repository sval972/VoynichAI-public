FIELDS={'IDENTITY','ANNOTATION_DEFINITION','ANNOTATION_CREATION','UNCERTAINTY','SCALE','VERSION','DOI','OTHER'}
ABSTRACTIONS={'UNKNOWN','INK_PIXELS','LAYOUT_REGIONS','TEXT_LINES','TRANSCRIPTION','OTHER'}
def validate(v,n):
 if type(v)is not dict or set(v)!={'PDF_page','view_status','claims','observations','inferences','unknowns','native_example_visible'}:raise ValueError('schema')
 if type(v['PDF_page'])is not int or v['PDF_page']!=n or v['view_status']not in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED']:raise ValueError('page/status')
 if type(v['claims'])is not list or len(v['claims'])>8 or v['native_example_visible']not in ['YES','NO','UNKNOWN']:raise ValueError('claims/visibility')
 for name in ['observations','inferences','unknowns']:
  if type(v[name])is not list or len(v[name])>16 or any(type(x)is not str or not 0<len(x)<=2000 for x in v[name]):raise ValueError('notes')
 for x in v['claims']:
  if type(x)is not dict or set(x)!={'field','literal','interpretation','confidence','abstraction'}:raise ValueError('claim')
  if x['field']not in FIELDS or x['confidence']not in ['HIGH','MEDIUM','LOW']or x['abstraction']not in ABSTRACTIONS:raise ValueError('claim enums')
  if type(x['literal'])is not str or not 0<len(x['literal'])<=240 or type(x['interpretation'])is not str or not 0<len(x['interpretation'])<=2000:raise ValueError('claim text')
 return True
def inventory(rows):
 if type(rows)is not list or len(rows)>4:raise ValueError('rows')
 for n,v in enumerate(rows,1):validate(v,n)
 if any(v['view_status']!='COMPLETE'for v in rows[:-1]):raise ValueError('view after stop')
 words=sum(len(x['literal'].split())for v in rows for x in v['claims'])
 if words>25:raise ValueError('literal word budget')
 good=[(v['PDF_page'],x)for v in rows if v['view_status']=='COMPLETE'for x in v['claims']if x['confidence']=='HIGH']
 identity=any(x['field']=='IDENTITY'and'diva-hisdb'in x['literal'].casefold()for n,x in good)
 definitions=[dict(PDF_page=n,**x)for n,x in good if x['field']=='ANNOTATION_DEFINITION'and x['abstraction']!='UNKNOWN']
 complete=len(rows)==4 and all(v['view_status']=='COMPLETE'for v in rows)
 return dict(complete_window=complete,literal_words=words,HIGH_identity=identity,HIGH_definitions=definitions,
  prediction_pass=bool(identity and definitions)if complete else None,human_visual_semantics_not_independently_certified=True)
