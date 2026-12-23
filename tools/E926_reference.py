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
 window=text[:16000];tail=len(text)-len(window)
 return dict(representation=kind,full_representation_scalars=len(text),serialized_return_bytes=size,
  window_scalars=len(window),unread_remainder_scalars=tail,window=window,
  full_representation_UTF8_SHA256=hashlib.sha256(text.encode('utf8')).hexdigest(),
  unread_remainder_UTF8_SHA256=hashlib.sha256(text[16000:].encode('utf8')).hexdigest(),
  window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),tool_raised=raw['tool_raised'])
