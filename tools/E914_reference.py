"""Separate envelope and manual institutional URI scanner, no producer imports."""
import json,hashlib,string,datetime
def project(raw,expected):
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
 window=text[:8000];tail=len(text)-len(window);alpha=set(string.ascii_letters+string.digits)
 pathchars=alpha|set('._~/-');bad_before=alpha|set('_:/@?&=.-');delimiters=set('"\x27()[]{}<>`,')
 occurrences=[];unique=[];cursor=0
 while True:
  first=window.find('https://',cursor)
  if first<0:break
  cursor=first+1
  if first and window[first-1]in bad_before:continue
  hostend=window.find('/',first+8)
  if hostend<0:continue
  host=window[first+8:hostend]
  if host!='unifr.ch'and not host.endswith('.unifr.ch'):continue
  labels=host.split('.')
  if any(not 1<=len(label)<=63 or label[0]not in alpha or label[-1]not in alpha or any(c not in alpha|{'-'}for c in label)for label in labels):continue
  start=hostend+1
  if start>=len(window)or window[start]not in alpha:continue
  end=start
  while end<len(window)and window[end]in pathchars:end+=1
  if end-start>240 or(end<len(window)and not(window[end].isspace()or window[end]in delimiters))or(end==len(window)and tail):continue
  if 'hisdb'not in window[start:end].lower():continue
  uri=window[first:end];eligible=uri.rstrip('/')!='https://diuf.unifr.ch/main/hisdoc/diva-hisdb'
  occurrences.append(dict(start=first,end=end,URL=uri,eligible=eligible,reason='NEW_LITERAL_LEAD_ONLY'if eligible else'CLOSED_ROUTE_INELIGIBLE'))
  if eligible and uri not in unique:unique.append(uri)
 if len(occurrences)>20 or len(unique)>5:raise ValueError('occurrence/candidate cap')
 return dict(representation=kind,full_representation_scalars=len(text),serialized_return_bytes=size,
  window_scalars=len(window),unread_remainder_scalars=tail,window=window,
  full_representation_UTF8_SHA256=hashlib.sha256(text.encode('utf8')).hexdigest(),
  unread_remainder_UTF8_SHA256=hashlib.sha256(text[8000:].encode('utf8')).hexdigest(),
  window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),literal_occurrences=occurrences,
  unique_candidate_URLs=unique,selected_URL=unique[0]if unique else None,tool_raised=raw['tool_raised'],
  prediction_pass=None if raw['tool_raised']else bool(unique),candidate_is_literal_locator_not_verified_provider_or_annotations=True)
