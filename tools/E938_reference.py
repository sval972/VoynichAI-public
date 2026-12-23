"""B: iterative typed-tree validation, explicit URI and context scanners."""
import json,hashlib,datetime,math
def project(record,expected_call):
 if type(record)!=dict or type(record.get('index'))!=int or record['index']!=0 or record.get('call_args')!=expected_call or type(record.get('tool_raised'))!=bool:raise ValueError('wrapper')
 clocks=[]
 for field in ('started_utc','finished_utc'):
  if type(record.get(field))!=str:raise ValueError('stamp')
  t=datetime.datetime.fromisoformat(record[field].replace('Z','+00:00'))
  if t.tzinfo is None or t.utcoffset()!=datetime.timedelta(0):raise ValueError('timezone')
  clocks.append(t)
 if clocks[0]>clocks[1]or len(json.dumps(record,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8'))>2**21:raise ValueError('time/size')
 stack=[(record,0)];count=0
 while stack:
  item,depth=stack.pop();count+=1
  if count>10000 or depth>16 or type(item)not in (dict,list,str,int,float,bool,type(None)):raise ValueError('tree limit/type')
  if type(item)==str and any(55296<=ord(c)<=57343 for c in item):raise ValueError('Unicode')
  if type(item)==float and not math.isfinite(item):raise ValueError('nonfinite')
  if type(item)==dict:
   for key,value in item.items():
    if type(key)!=str:raise ValueError('key')
    stack.extend([(key,depth+1),(value,depth+1)])
  elif type(item)==list:stack.extend((value,depth+1)for value in item)
 raw=record['return_value'];encoded=json.dumps(raw,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8')
 if type(raw)==str:form='STRING';text=raw
 elif type(raw)==dict and type(raw.get('content'))==list:
  form='ORDERED_TEXT_BLOCKS';parts=[]
  for part in raw['content']:
   if type(part)==dict and part.get('type')=='text'and type(part.get('text'))==str:parts.append(part['text'])
  text='\n'.join(parts)
 else:form='CANONICAL_JSON';text=json.dumps(raw,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
 first=text[:8000];remainder=text[8000:];occurrences=[];documents=[];bad_prefix='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_:/@?&#=.-';ends='"\x27()[]{}<>`,'
 for start in range(len(first)):
  if start>0 and first[start-1]in bad_prefix:continue
  scheme='https://'if first.startswith('https://',start)else'http://'if first.startswith('http://',start)else None
  if scheme is None:continue
  cursor=start+len(scheme);host='ieeexplore.ieee.org/'
  if first[cursor:cursor+len(host)]!=host:continue
  cursor+=len(host)
  if first.startswith('abstract/document/',cursor):cursor+=18
  elif first.startswith('document/',cursor):cursor+=9
  else:continue
  digits_start=cursor
  while cursor<len(first)and first[cursor]in '0123456789':cursor+=1
  identity=first[digits_start:cursor]
  if len(identity)==0 or len(identity)>12 or identity[0]=='0':continue
  if cursor<len(first)and first[cursor]=='/':cursor+=1
  if cursor<len(first)and not(first[cursor].isspace()or first[cursor]in ends):continue
  low=max(0,start-512);high=min(len(first),cursor+512);normalized=''.join(c for c in first[low:high]if not c.isspace()).casefold();context_ok=any(key in normalized for key in ('h-dibco2016','hdibco2016'))and any(key in normalized for key in ('competition','contest'))
  if cursor==len(first)and remainder:why='INELIGIBLE_WINDOW_EDGE'
  elif identity=='8270154':why='INELIGIBLE_CLOSED_DOCUMENT'
  elif context_ok is False:why='INELIGIBLE_CONTEXT'
  else:why='RELATED_LITERAL_LEAD_ONLY'
  literal=first[start:cursor];ok=why=='RELATED_LITERAL_LEAD_ONLY';occurrences.append(dict(start=start,end=cursor,URL=literal,document_ID=identity,context_start=low,context_end=high,registered_context_match=context_ok,eligible=ok,reason=why))
  if len(occurrences)>32:raise ValueError('many occurrences')
  if ok:
   positions=[i for i,row in enumerate(documents)if row['document_ID']==identity]
   if not positions:documents.append(dict(document_ID=identity,representative_URL=literal,first_occurrence_index=len(occurrences)-1,literal_occurrence_indices=[],literal_URLs_in_source_order=[]));which=len(documents)-1
   else:which=positions[0]
   documents[which]['literal_occurrence_indices'].append(len(occurrences)-1)
   if literal not in documents[which]['literal_URLs_in_source_order']:documents[which]['literal_URLs_in_source_order'].append(literal)
   if len(documents)>8:raise ValueError('many identities')
 digest=lambda s:hashlib.sha256(s.encode('utf8')).hexdigest()
 return dict(representation=form,full_representation_scalars=len(text),serialized_return_bytes=len(encoded),window_scalars=len(first),unread_remainder_scalars=len(remainder),window=first,full_representation_UTF8_SHA256=digest(text),window_UTF8_SHA256=digest(first),unread_remainder_UTF8_SHA256=digest(remainder),JSON_nodes_checked=count,literal_occurrences=occurrences,unique_candidate_documents=documents,selected_URL=documents[0]['representative_URL']if documents else None,selected_document_ID=documents[0]['document_ID']if documents else None,tool_raised=record['tool_raised'],prediction_pass=None if record['tool_raised']else len(documents)>0,candidate_is_related_locator_not_work_identity_or_annotation_truth=True)
