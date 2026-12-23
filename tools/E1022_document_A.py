import json,hashlib
from datetime import datetime,timedelta
def project(e,call):
 if type(e)is not dict or set(e)!={'index','call_args','started_utc','finished_utc','return_value','tool_raised'}or type(e['index'])is not int or e['index']!=0 or e['call_args']!=call or type(e['tool_raised'])is not bool:raise ValueError('envelope')
 ts=[]
 for k in ['started_utc','finished_utc']:
  if type(e[k])is not str:raise ValueError('clock type')
  t=datetime.fromisoformat(e[k].replace('Z','+00:00'))
  if t.tzinfo is None or t.utcoffset()!=timedelta(0):raise ValueError('UTC')
  ts.append(t)
 if ts[1]<ts[0]:raise ValueError('clock order')
 v=e['return_value'];flag=v.get('isError',False)if type(v)is dict else False
 if type(flag)is not bool:raise ValueError('service flag')
 raw=json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8')
 if len(raw)>2**21:raise ValueError('serialized cap')
 error=e['tool_raised']or flag
 if error:return dict(explicit_tool_or_service_error=True,serialized_return_bytes=len(raw),representation=None,full_representation_scalars=None,full_representation_UTF8_SHA256=None,window_scalars=None,window_UTF8_SHA256=None,window=None,omitted_scalars=None,omitted_UTF8_SHA256=None,complete_admitted_representation=False)
 if type(v)is str:mode='STRING';full=v
 elif type(v)is dict and type(v.get('content'))is list:mode='ORDERED_TEXT_BLOCKS';full='\n'.join(x['text']for x in v['content']if type(x)is dict and x.get('type')=='text'and type(x.get('text'))is str)
 else:mode='CANONICAL_JSON';full=json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
 if len(full)>16384 or len(full.encode('utf8'))>16384:raise ValueError('representation cap')
 window=full;tail=full[len(full):];h=lambda x:hashlib.sha256(x.encode('utf8')).hexdigest()
 return dict(explicit_tool_or_service_error=False,serialized_return_bytes=len(raw),representation=mode,full_representation_scalars=len(full),full_representation_UTF8_SHA256=h(full),window_scalars=len(window),window_UTF8_SHA256=h(window),window=window,omitted_scalars=len(tail),omitted_UTF8_SHA256=h(tail),complete_admitted_representation=True)
