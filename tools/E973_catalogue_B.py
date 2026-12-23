"""Independent JSON decoder, manual title/DOI/schema scans; no A imports."""
import json,string
TITLE='Cipher Key Instructions in Early Modern Europe: Analysis and Text Edition'
def normalize(data):
 if type(data)!=bytes or len(data)>1048576:raise ValueError('byte cap')
 def object_rows(rows):
  keys=[];values={}
  for k,v in rows:
   if k in keys:raise ValueError('duplicate')
   keys.append(k);values[k]=v
  return values
 def no_constant(c):raise ValueError('JSON constant')
 decoder=json.JSONDecoder(object_pairs_hook=object_rows,parse_constant=no_constant);obj=decoder.decode(data.decode('utf-8'));todo=[obj]
 while todo:
  value=todo.pop()
  if type(value)==str:
   for ch in value:
    if ord(ch)in range(55296,57344):raise ValueError('Unicode scalar')
  elif type(value)==list:todo.extend(value)
  elif type(value)==dict:todo.extend(value.keys());todo.extend(value.values())
 if type(obj)!=dict or obj.get('status')!='ok'or obj.get('message-type')!='work-list'or type(obj.get('message'))!=dict:raise ValueError('Crossref envelope')
 message=obj['message'];entries=message.get('items');count=message.get('total-results')
 if type(count)!=int or count<0 or type(entries)!=list or len(entries)>3 or count<len(entries):raise ValueError('record limits')
 def lower_space(s):
  result=[];pending=False
  for ch in s:
   if ch in ' \t\r\n\f\v':pending=True;continue
   if pending and result:result.append(' ')
   pending=False;result.append(chr(ord(ch)+32)if 'A'<=ch<='Z'else ch)
  return ''.join(result)
 records=[];first=None;allowed=['DOI','title','URL','link','type','issued']
 for position,record in enumerate(entries):
  if type(record)!=dict or any(k not in allowed for k in record):raise ValueError('selected fields')
  fields={k:record.get(k)for k in allowed};d=fields['DOI'];ts=fields['title'];u=fields['URL'];links=fields['link'];typ=fields['type'];date=fields['issued']
  for value,limit in [(d,200),(u,1024),(typ,128)]:
   if value is not None and(type(value)!=str or len(value)>limit):raise ValueError('scalar bounds')
  if d is not None and any(ord(c)<33 or ord(c)>126 for c in d):raise ValueError('DOI codepoints')
  if ts is not None:
   if type(ts)!=list or len(ts)>3:raise ValueError('titles array')
   size=0
   for text in ts:
    if type(text)!=str:raise ValueError('title string')
    size+=len(text)
   if size>512:raise ValueError('title total')
  if date is not None:
   if type(date)!=dict or list(date)!=['date-parts']:raise ValueError('issued keys')
   parts=date['date-parts']
   if type(parts)!=list or len(parts)!=1 or type(parts[0])!=list or len(parts[0])not in [1,2,3]:raise ValueError('issued parts')
   for n in parts[0]:
    if type(n)!=int or n<0 or n>9999:raise ValueError('issued number')
  if links is not None:
   if type(links)!=list or len(links)>8:raise ValueError('links array')
   for link in links:
    if type(link)!=dict:raise ValueError('link object')
    for key,value in link.items():
     if key not in ['URL','content-type','content-version','intended-application']:raise ValueError('link field')
     if value is not None and(type(value)!=str or len(value)>(1024 if key=='URL'else 128)):raise ValueError('link bound')
  hit=False
  if ts is not None:
   for t in ts:
    if lower_space(t)==lower_space(TITLE):hit=True
  valid=False
  if d is not None and d.startswith('10.'):
   before,sep,after=d[3:].partition('/');chars=string.ascii_letters+string.digits+'._;()/:+-'
   valid=bool(sep and 4<=len(before)<=9 and all(c in string.digits for c in before)and 1<=len(after)<=160 and all(c in chars for c in after))
  records.append({'index':position,'field_presence':sorted(record),'DOI':d,'titles':ts,'reported_URL':u,'reported_links':links,'type':typ,'issued':date,'derived_title_match':hit,'DOI_grammar_valid':valid})
  if first is None and hit and valid:first=position
 selected=records[first]['DOI']if first is not None else None
 return {'total_results':count,'returned_records':len(records),'records':records,'selected_record_index':first,'selected_DOI':selected,'derived_resolver_URL':('https://doi.org/'+selected if selected is not None else None),'derived_URL_not_observed_publisher_or_work_authentication':True,'prediction_pass':first is not None,'P1':('EXACT_TITLE_DOI_CATALOGUE_LEAD_ONLY'if first is not None else'NO_EXACT_TITLE_DOI_IN_FIXED_CATALOGUE')}

def inspect_packet(path):
 from tools import E973_io as io
 from tools.E973_packet import load
 from tools.E973_headers_B import decide
 p,folder=load(path);headers=decide(p['response_status'],p['header_pairs'])
 if p['header_decision']!=headers:raise ValueError('header disagreement')
 result={k:p[k]for k in ['source_status','response_status','url','logical_open_calls','complete_entity_bytes','complete_entity_SHA256','partial_entity_bytes','partial_entity_SHA256','error_type']};result['header_decision']=headers
 if p['source_status']=='COMPLETE_ENTITY'and p['response_url']==p['url']and headers['status']=='HEADER_READY':
  metadata=normalize((folder/'entity.bin').read_bytes());result.update(catalogue=metadata,prediction_pass=metadata['prediction_pass'],P1=metadata['P1'])
 else:result.update(catalogue=None,prediction_pass=None,P1='UNASSESSED_CATALOGUE_SOURCE')
 return result
