"""Whole canonical JSON window; no lexical or semantic source selection."""
import json,hashlib,datetime
PREFIX='E1094 BEGIN COMPLETE MANAGED DOCUMENTATION RETURN\n'
SUFFIX='\nE1094 END COMPLETE MANAGED DOCUMENTATION RETURN\n'
def project(e,call):
 assert type(e)is dict and set(e)=={'index','call_args','started_utc','finished_utc','return_value','tool_raised'}
 assert type(e['index'])is int and e['index']==0 and e['call_args']==call and type(e['tool_raised'])is bool
 dates=[datetime.datetime.fromisoformat(e[k].replace('Z','+00:00'))for k in ['started_utc','finished_utc']]
 assert all(t.tzinfo is not None and t.utcoffset()==datetime.timedelta(0)for t in dates)and dates[0]<=dates[1]
 value=e['return_value'];flag=value.get('isError',False)if type(value)is dict else False;assert type(flag)is bool
 def scalar(v):
  if type(v)is str:assert all(not 0xD800<=ord(c)<=0xDFFF for c in v)
  elif type(v)is dict:
   for k,x in v.items():assert type(k)is str;scalar(k);scalar(x)
  elif type(v)is list:
   for x in v:scalar(x)
  else:assert v is None or type(v)in [bool,int,float]
 scalar(value);text=json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False);raw=(PREFIX+text+SUFFIX).encode('ascii');assert len(raw)<=24576
 error=e['tool_raised']or flag
 return dict(view=None if error else raw.decode('ascii'),view_bytes=None if error else len(raw),view_SHA256=None if error else hashlib.sha256(raw).hexdigest(),explicit_tool_or_service_error=error,prediction_pass=None,representation='WHOLE_CANONICAL_ASCII_JSON',no_semantic_projection_before_human_view=True)
