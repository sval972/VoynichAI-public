"""Pre-selection metadata only. No literal or source-content scan."""
import json,hashlib,math
from datetime import datetime,timedelta
FIELDS={'index','call_args','started_utc','finished_utc','return_value','tool_raised'}
def parse(raw):
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError('duplicate')
   d[k]=v
  return d
 def bad(x):raise ValueError('nonfinite')
 value=json.loads(raw.decode('utf8'),object_pairs_hook=pairs,parse_constant=bad)
 todo=[value]
 while todo:
  x=todo.pop()
  if type(x)is float and not math.isfinite(x):raise ValueError('nonfinite numeric value')
  if isinstance(x,str):x.encode('utf8')
  elif isinstance(x,dict):todo.extend(x);todo.extend(x.values())
  elif isinstance(x,list):todo.extend(x)
 return value
def evaluate(raw,original,call):
 c={'raw_wrapper_cap':len(raw)<=4194304};n={'raw_wrapper_bytes':len(raw),'serialized_return_bytes':None,'representation_scalars':None};e=o=None
 try:e=parse(raw);c['strict_wrapper_JSON']=True
 except(ValueError,UnicodeError,RecursionError):c['strict_wrapper_JSON']=False
 try:o=parse(original);c['strict_original_JSON']=True
 except(ValueError,UnicodeError,RecursionError):c['strict_original_JSON']=False
 for k in ['envelope_fields','index','call_args','raised_flag','UTC_clocks','ordered_clocks','saved_return_equality','serialized_return_cap','representation_cap']:c[k]=None
 mode=None
 if c['strict_wrapper_JSON']:
  c['envelope_fields']=type(e)is dict and set(e)==FIELDS
  if type(e)is dict:
   c['index']=type(e.get('index'))is int and e['index']==0
   c['call_args']=e.get('call_args')==call
   c['raised_flag']=type(e.get('tool_raised'))is bool
   try:
    dates=[datetime.fromisoformat(e[k].replace('Z','+00:00')) for k in ['started_utc','finished_utc']if type(e.get(k))is str]
    c['UTC_clocks']=len(dates)==2 and all(d.tzinfo is not None and d.utcoffset()==timedelta(0)for d in dates)
   except(ValueError,OverflowError):c['UTC_clocks']=False
   if c['UTC_clocks']:c['ordered_clocks']=dates[0]<=dates[1]
   if 'return_value'in e:
    v=e['return_value']
    if c['strict_original_JSON']:c['saved_return_equality']=v==o
    b=json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8');n['serialized_return_bytes']=len(b);c['serialized_return_cap']=len(b)<=2097152
    if type(v)is str:mode='STRING';s=v
    elif type(v)is dict and type(v.get('content'))is list:mode='ORDERED_TEXT_BLOCKS';s='\n'.join(x['text']for x in v['content']if type(x)is dict and x.get('type')=='text'and type(x.get('text'))is str)
    else:mode='CANONICAL_JSON';s=json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
    n['representation_scalars']=len(s);c['representation_cap']=len(s)<=16384
 return dict(checks=c,sizes=n,representation=mode,failed_checks=sorted(k for k,v in c.items()if v is False),prediction_pass=any(v is False for v in c.values()),raw_wrapper_SHA256=hashlib.sha256(raw).hexdigest(),original_return_SHA256=hashlib.sha256(original).hexdigest(),no_URI_or_source_prose_scan=True)
