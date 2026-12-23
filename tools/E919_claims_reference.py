def inventory(rows):
 if type(rows)!=list or len(rows)>4:raise ValueError('rows')
 total=0;hasidentity=False;defs=[];ended=False
 for number,row in enumerate(rows,1):
  if type(row)!=dict or set(row)!={'PDF_page','view_status','claims','observations','inferences','unknowns','native_example_visible'}:raise ValueError('row')
  if type(row['PDF_page'])!=int or row['PDF_page']!=number or row['view_status']not in ('COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED')or ended:raise ValueError('schedule')
  if row['view_status']!='COMPLETE':ended=True
  if row['native_example_visible']not in ('YES','NO','UNKNOWN')or type(row['claims'])!=list or len(row['claims'])>8:raise ValueError('visibility/cap')
  for key in ('observations','inferences','unknowns'):
   if type(row[key])!=list or len(row[key])>16:raise ValueError('notes')
   for item in row[key]:
    if type(item)!=str or len(item)<1 or len(item)>2000:raise ValueError('note text')
  for claim in row['claims']:
   if type(claim)!=dict or set(claim)!={'field','literal','interpretation','confidence','abstraction'}:raise ValueError('claim')
   field=claim['field'];abstraction=claim['abstraction'];confidence=claim['confidence']
   if field not in ('IDENTITY','ANNOTATION_DEFINITION','ANNOTATION_CREATION','UNCERTAINTY','SCALE','VERSION','DOI','OTHER')or abstraction not in ('UNKNOWN','INK_PIXELS','LAYOUT_REGIONS','TEXT_LINES','TRANSCRIPTION','OTHER')or confidence not in ('HIGH','MEDIUM','LOW'):raise ValueError('enums')
   for key,limit in [('literal',240),('interpretation',2000)]:
    if type(claim[key])!=str or not 1<=len(claim[key])<=limit:raise ValueError('text')
   total+=len(claim['literal'].split())
   if row['view_status']=='COMPLETE'and confidence=='HIGH':
    if field=='IDENTITY'and'diva-hisdb'in claim['literal'].casefold():hasidentity=True
    if field=='ANNOTATION_DEFINITION'and abstraction!='UNKNOWN':defs.append({'PDF_page':number,**claim})
 if total>25:raise ValueError('word cap')
 full=len(rows)==4 and not ended
 return dict(complete_window=full,literal_words=total,HIGH_identity=hasidentity,HIGH_definitions=defs,
  prediction_pass=(hasidentity and len(defs)>0)if full else None,human_visual_semantics_not_independently_certified=True)
