import json,hashlib,datetime
def project(packet,args):
 fields=['index','call_args','started_utc','finished_utc','return_value','tool_raised']
 if not isinstance(packet,dict)or sorted(packet)!=sorted(fields):raise ValueError('fields')
 if type(packet['index'])!=int or packet['index']!=0 or packet['call_args']!=args or type(packet['tool_raised'])!=bool:raise ValueError('fixed envelope values')
 dates=[]
 for key in fields[2:4]:
  value=packet[key]
  if not isinstance(value,str):raise ValueError('time')
  d=datetime.datetime.fromisoformat(value.replace('Z','+00:00'))
  if d.utcoffset()!=datetime.timedelta():raise ValueError('UTC')
  dates.append(d)
 if not dates[0]<=dates[1]:raise ValueError('order')
 value=packet['return_value'];service=False
 if isinstance(value,dict):service=value.get('isError',False)
 if type(service)!=bool:raise ValueError('service flag')
 size=len(json.JSONEncoder(ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(value).encode('utf-8'))
 if size>2097152:raise ValueError('serialized limit')
 if packet['tool_raised']or service:
  return dict(explicit_tool_or_service_error=True,serialized_return_bytes=size,representation=None,full_representation_scalars=None,full_representation_UTF8_SHA256=None,window_scalars=None,window_UTF8_SHA256=None,window=None,omitted_scalars=None,omitted_UTF8_SHA256=None,complete_admitted_representation=False)
 if isinstance(value,str):kind='STRING';body=value
 elif isinstance(value,dict)and isinstance(value.get('content'),list):
  kind='ORDERED_TEXT_BLOCKS';blocks=[]
  for block in value['content']:
   if isinstance(block,dict)and block.get('type')=='text'and isinstance(block.get('text'),str):blocks.append(block['text'])
  body='\n'.join(blocks)
 else:kind='CANONICAL_JSON';body=json.JSONEncoder(sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(value)
 length=len(body)
 if length>16384 or len(body.encode('utf-8'))>16384:raise ValueError('whole representation limit')
 shown=''.join(body);unshown=body[len(shown):]
 def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
 return dict(explicit_tool_or_service_error=False,serialized_return_bytes=size,representation=kind,full_representation_scalars=length,full_representation_UTF8_SHA256=digest(body),window_scalars=len(shown),window_UTF8_SHA256=digest(shown),window=shown,omitted_scalars=len(unshown),omitted_UTF8_SHA256=digest(unshown),complete_admitted_representation=True)
