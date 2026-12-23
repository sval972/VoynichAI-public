"""Separate recursive JSON/type/count implementation; no locator processing."""
import json,hashlib,datetime,math
def decode(data):
 def obj(seq):
  if len({k for k,v in seq})!=len(seq):raise ValueError('duplicate')
  return dict(seq)
 def constant(_):raise ValueError('constant')
 x=json.JSONDecoder(object_pairs_hook=obj,parse_constant=constant).decode(data.decode('utf-8'))
 def walk(v):
  if isinstance(v,float)and not math.isfinite(v):raise ValueError('nonfinite numeric value')
  if type(v)is str:v.encode('utf-8')
  if type(v)is list:
   for a in v:walk(a)
  if type(v)is dict:
   for k,a in v.items():walk(k);walk(a)
 walk(x);return x
def evaluate(raw,original,call):
 checks=dict(raw_wrapper_cap=not len(raw)>4*1024*1024);sizes=dict(raw_wrapper_bytes=len(raw),serialized_return_bytes=None,representation_scalars=None)
 vals=[]
 for data,key in [(raw,'strict_wrapper_JSON'),(original,'strict_original_JSON')]:
  try:vals.append(decode(data));checks[key]=True
  except(ValueError,UnicodeError,RecursionError):vals.append(None);checks[key]=False
 names=['envelope_fields','index','call_args','raised_flag','UTC_clocks','ordered_clocks','saved_return_equality','serialized_return_cap','representation_cap']
 checks.update({k:None for k in names});mode=None
 if checks['strict_wrapper_JSON']:
  e=vals[0];checks['envelope_fields']=isinstance(e,dict)and sorted(e)==sorted(['index','call_args','started_utc','finished_utc','return_value','tool_raised'])
  if isinstance(e,dict):
   checks['index']=type(e.get('index'))==int and e.get('index')==0;checks['call_args']=e.get('call_args')==call;checks['raised_flag']=type(e.get('tool_raised'))==bool
   ts=[]
   for name in ['started_utc','finished_utc']:
    v=e.get(name)
    try:
     d=datetime.datetime.fromisoformat(v.replace('Z','+00:00'))if isinstance(v,str)else None
     if d is not None and d.utcoffset()==datetime.timedelta():ts.append(d)
    except(ValueError,OverflowError):pass
   checks['UTC_clocks']=len(ts)==2
   if len(ts)==2:checks['ordered_clocks']=not ts[1]<ts[0]
   if 'return_value'in e:
    value=e['return_value']
    if checks['strict_original_JSON']:checks['saved_return_equality']=value==vals[1]
    encoded=json.JSONEncoder(ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(value).encode('utf-8');sizes['serialized_return_bytes']=len(encoded);checks['serialized_return_cap']=len(encoded)<=2*1024*1024
    if isinstance(value,str):mode='STRING';count=len(value)
    elif isinstance(value,dict)and isinstance(value.get('content'),list):
     mode='ORDERED_TEXT_BLOCKS';lengths=[]
     for block in value['content']:
      if isinstance(block,dict)and block.get('type')=='text'and isinstance(block.get('text'),str):lengths.append(len(block['text']))
     count=sum(lengths)+max(0,len(lengths)-1)
    else:mode='CANONICAL_JSON';count=len(json.JSONEncoder(ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode(value))
    sizes['representation_scalars']=count;checks['representation_cap']=count<=16*1024
 failed=sorted(k for k in checks if checks[k]is False)
 return dict(checks=checks,sizes=sizes,representation=mode,failed_checks=failed,prediction_pass=bool(failed),raw_wrapper_SHA256=hashlib.sha256(raw).hexdigest(),original_return_SHA256=hashlib.sha256(original).hexdigest(),no_URI_or_source_prose_scan=True)
