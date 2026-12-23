"""Separate recursive encoder and envelope checker; no producer imports."""
import datetime,hashlib,math,json
def encode(x):
 if x is None:return'null'
 if type(x)is bool:return'true'if x else'false'
 if type(x)is int:return str(x)
 if type(x)is float:
  assert math.isfinite(x);return json.dumps(x,allow_nan=False)
 if type(x)is str:
  out=['"'];escape={34:'\\"',92:'\\\\',8:'\\b',12:'\\f',10:'\\n',13:'\\r',9:'\\t'}
  for c in x:
   n=ord(c);assert not 0xD800<=n<=0xDFFF
   if n in escape:out.append(escape[n])
   elif n<32 or n>126:
    if n<=65535:out.append('\\u%04x'%n)
    else:n-=65536;out.extend(['\\u%04x'%(55296+n//1024),'\\u%04x'%(56320+n%1024)])
   else:out.append(c)
  return ''.join(out)+'"'
 if type(x)is list:return'['+','.join(encode(v)for v in x)+']'
 assert type(x)is dict and all(type(k)is str for k in x)
 return'{'+','.join(encode(k)+':'+encode(x[k])for k in sorted(x))+'}'
def project(v,want):
 assert type(v)==dict and sorted(v)==sorted(['index','call_args','started_utc','finished_utc','return_value','tool_raised'])
 assert type(v['index'])==int and v['index']==0 and type(v['tool_raised'])==bool and v['call_args']==want
 ts=[]
 for name in ('started_utc','finished_utc'):
  assert type(v[name])==str;t=datetime.datetime.fromisoformat(v[name].replace('Z','+00:00'));assert t.tzinfo and t.utcoffset()==datetime.timedelta(0);ts.append(t)
 assert ts[1]>=ts[0];obj=v['return_value'];err=obj.get('isError',False)if type(obj)==dict else False;assert type(err)==bool
 out=('E1098 BEGIN COMPLETE MANAGED DOCUMENTATION RETURN\n'+encode(obj)+'\nE1098 END COMPLETE MANAGED DOCUMENTATION RETURN\n').encode('ascii');assert len(out)<=24576;bad=err or v['tool_raised']
 return dict(view=None if bad else out.decode('ascii'),view_bytes=None if bad else len(out),view_SHA256=None if bad else hashlib.sha256(out).hexdigest(),explicit_tool_or_service_error=bad,prediction_pass=None,representation='WHOLE_CANONICAL_ASCII_JSON',no_semantic_projection_before_human_view=True)
