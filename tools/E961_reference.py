"""Separate manual literal scanner; no producer imports or URI normalization."""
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
 if size>2097152:raise ValueError('cap')
 if type(value)==str:kind='STRING';text=value
 elif type(value)==dict and type(value.get('content'))==list:
  kind='ORDERED_TEXT_BLOCKS';text='\n'.join(b['text']for b in value['content']if type(b)==dict and b.get('type')=='text'and type(b.get('text'))==str)
 else:kind='CANONICAL_JSON';text=json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
 window=text[:8000];tail=len(text)-len(window);letters=set(string.ascii_letters+string.digits);before=letters|set('_:/@?&#=.-');paths=letters|set('.:/');delimiters=set('"\x27()[]{}<>`,');cursor=0;occ=[];unique=[]
 while True:
  first=window.find('https://',cursor)
  if first<0:break
  cursor=first+1
  if first and window[first-1]in before:continue
  prefix='https://gallica.bnf.fr/'
  if not window.startswith(prefix,first):continue
  start=first+len(prefix);end=start
  while end<len(window)and window[end]in paths:end+=1
  if(end<len(window)and not(window[end].isspace()or window[end]in delimiters))or(end==len(window)and tail):continue
  path=window[start:end]
  if path.startswith('view3if/ga/'):path=path[len('view3if/ga/'):]
  if not path.startswith('ark:/12148/'):continue
  body=path[len('ark:/12148/'):];n=0
  while n<len(body)and body[n]in letters:n+=1
  if not 1<=n<=64:continue
  suffix=body[n:]
  if suffix not in ['', '.item']:
   if not suffix.startswith('/f'):continue
   rest=suffix[2:];k=0
   while k<len(rest)and rest[k]in string.digits:k+=1
   if not 1<=k<=6 or rest[k:]not in ['', '.item', '.image']:continue
  uri=window[first:end];occ.append(dict(start=first,end=end,URL=uri,eligible=True,reason='LITERAL_LEAD_ONLY'))
  if uri not in unique:unique.append(uri)
 if len(occ)>20 or len(unique)>5:raise ValueError('candidate cap')
 return dict(representation=kind,full_representation_scalars=len(text),serialized_return_bytes=size,window_scalars=len(window),unread_remainder_scalars=tail,window=window,
  full_representation_UTF8_SHA256=hashlib.sha256(text.encode('utf8')).hexdigest(),unread_remainder_UTF8_SHA256=hashlib.sha256(text[8000:].encode('utf8')).hexdigest(),
  window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),literal_occurrences=occ,unique_candidate_URLs=unique,selected_URL=unique[0]if unique else None,
  tool_raised=raw['tool_raised'],prediction_pass=None if raw['tool_raised']else bool(unique),candidate_is_literal_locator_not_verified_provider_work_or_mechanism=True)
