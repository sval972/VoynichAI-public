"""Separate envelope and manual institutional URI scanner, no producer imports."""
import json,hashlib,string,datetime
def _literal_project(raw,expected):
 if type(raw)!=dict or type(raw.get('index'))!=int or raw['index']!=0:raise ValueError('index')
 if raw.get('call_args')!=expected or type(raw.get('tool_raised'))!=bool:raise ValueError('call')
 times=[]
 for key in ['started_utc','finished_utc']:
  if type(raw.get(key))!=str:raise ValueError('time type')
  stamp=datetime.datetime.fromisoformat(raw[key].replace('Z','+00:00'))
  if stamp.tzinfo is None or stamp.utcoffset()!=datetime.timedelta(0):raise ValueError('UTC')
  times.append(stamp)
 if times[1]<times[0]:raise ValueError('chronology')
 value=raw['return_value'];size=len(json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8'))
 if size>2097152:raise ValueError('return cap')
 if type(value)==str:kind='STRING';text=value
 elif type(value)==dict and type(value.get('content'))==list:
  kind='ORDERED_TEXT_BLOCKS';text='\n'.join(b['text']for b in value['content']if type(b)==dict and b.get('type')=='text'and type(b.get('text'))==str)
 else:kind='CANONICAL_JSON';text=json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
 if len(text)>16384:raise ValueError('complete representation cap')
 window=text;tail=len(text)-len(window);alpha=set(string.ascii_letters+string.digits)
 pathchars=alpha|set('._~+/-');bad_before=alpha|set('_:/@?&=.-');delimiters=set('"\x27()[]{}<>`,')
 occurrences=[];unique=[];cursor=0
 while True:
  first=window.find('https://',cursor)
  if first<0:break
  cursor=first+1
  if first and not(window[first-1].isspace()or window[first-1]in delimiters):continue
  hostend=window.find('/',first+8)
  if hostend<0:continue
  host=window[first+8:hostend]
  if host not in ['zenodo.org']:continue
  labels=host.split('.')
  if any(not 1<=len(label)<=63 or label[0]not in alpha or label[-1]not in alpha or any(c not in alpha|{'-'}for c in label)for label in labels):continue
  start=hostend+1
  if not window.startswith('records/',start):continue
  start+=len('records/')
  if start>=len(window)or window[start]not in '123456789':continue
  end=start
  while end<len(window)and window[end]in '0123456789':end+=1
  if end-start>12 or(end<len(window)and not(window[end].isspace()or window[end]in delimiters))or(end==len(window)and tail):continue
  uri=window[first:end];eligible=True
  occurrences.append(dict(start=first,end=end,URL=uri,eligible=eligible,reason='PROPOSED_LITERAL_LOCATOR_ONLY'if eligible else'CLOSED_ROUTE_INELIGIBLE'))
  if eligible and uri not in unique:unique.append(uri)
 if len(occurrences)>20 or len(unique)>5:raise ValueError('occurrence/candidate cap')
 return dict(representation=kind,full_representation_scalars=len(text),serialized_return_bytes=size,
  window_scalars=len(window),unread_remainder_scalars=tail,window=window,
  full_representation_UTF8_SHA256=hashlib.sha256(text.encode('utf8')).hexdigest(),
  unread_remainder_UTF8_SHA256=hashlib.sha256(text[len(text):].encode('utf8')).hexdigest(),
  window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),literal_occurrences=occurrences,
  unique_candidate_URLs=unique,selected_URL=unique[0]if unique else None,tool_raised=raw['tool_raised'],
  prediction_pass=None if raw['tool_raised']else bool(unique),candidate_is_literal_locator_not_verified_provider_or_annotations=True)


def project(envelope,call):
 if type(envelope)is not dict or set(envelope)!={'index','call_args','started_utc','finished_utc','return_value','tool_raised'}:raise ValueError('exact envelope')
 value=envelope['return_value'];flag=value.get('isError',False)if type(value)is dict else False
 if type(flag)is not bool:raise ValueError('explicit service flag type')
 size=len(json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8'))
 if size>2**21:raise ValueError('serialized return cap')
 error=envelope['tool_raised']is True or flag
 safe=dict(envelope)
 if error:safe['return_value']=''
 p=_literal_project(safe,call);p.pop('window',None);p['serialized_return_bytes']=size;p['explicit_tool_or_service_error']=error;p['complete_admitted_representation']=not error
 if error:
  p['prediction_pass']=None;p['selected_URL']=None;p['unique_candidate_URLs']=[];p['literal_occurrences']=[]
  for key in ['full_representation_scalars','window_scalars','unread_remainder_scalars','full_representation_UTF8_SHA256','unread_remainder_UTF8_SHA256','window_UTF8_SHA256']:p[key]=None
 return p
