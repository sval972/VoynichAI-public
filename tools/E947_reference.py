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
 window=text[:8000];tail=len(text)-len(window);occ=[];coverage=[]
 wordchars=set(string.ascii_letters+string.digits+'_')
 def lower(c):return chr(ord(c)+32)if 'A'<=c<='Z'else c
 for index,words in enumerate([['gasparis','schotti'],['schola','steganographica']]):
  found=[]
  for start in range(len(window)):
   if start and window[start-1]in wordchars:continue
   end=start;ok=True
   for wi,word in enumerate(words):
    if wi:
     initial=end
     while end<len(window)and window[end].isspace():end+=1
     if end==initial:ok=False;break
    for letter in word:
     if end>=len(window)or lower(window[end])!=letter:ok=False;break
     end+=1
    if not ok:break
   if not ok or(end<len(window)and window[end]in wordchars)or(end==len(window)and tail):continue
   found.append(dict(phrase_index=index,start=start,end=end,literal=window[start:end]))
  if len(found)>20:raise ValueError('phrase cap')
  coverage.append(bool(found));occ.extend(found)
 occ.sort(key=lambda x:(x['start'],x['end'],x['phrase_index']))
 return dict(representation=kind,full_representation_scalars=len(text),serialized_return_bytes=size,window_scalars=len(window),unread_remainder_scalars=tail,window=window,
  full_representation_UTF8_SHA256=hashlib.sha256(text.encode('utf8')).hexdigest(),unread_remainder_UTF8_SHA256=hashlib.sha256(text[8000:].encode('utf8')).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),
  literal_occurrences=occ,phrase_coverage=coverage,tool_raised=raw['tool_raised'],prediction_pass=None if raw['tool_raised']else all(coverage),literal_presence_not_source_authentication=True)
