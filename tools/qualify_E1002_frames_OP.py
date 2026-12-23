from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
from tools.E1002_frame_A import project as A
from tools.E1002_frame_B import project as B
from tools.E1002_view import render
from tools.E1000_frame_A import parse
from tools.E1000_frame_B import decode
call={'open':[{'ref_id':'https://owned.invalid/README.md'}],'response_length':'short'}
base=dict(index=0,call_args=call,started_utc='2026-10-22T00:00:00Z',finished_utc='2026-10-22T00:00:01+00:00',tool_raised=False,return_value='owned')
cases=[]
def good(name,e,text=None,error=False):
 a=A(e,call);b=B(e,call);assert a==b,name;assert a['explicit_tool_or_service_error']is error,name
 if error:assert all(a[k]is None for k in ['window','full_representation_scalars','window_scalars','omitted_scalars'])
 else:
  assert a['window']==text[:4096]and a['omitted_scalars']==max(0,len(text)-4096)and a['full_representation_scalars']==len(text),name
  assert a['window_UTF8_SHA256']==hashlib.sha256(text[:4096].encode()).hexdigest()
 render(a);cases.append(name)
good('string',base,'owned');good('empty',dict(base,return_value=''),'')
good('ordered blocks',dict(base,return_value={'content':[{'type':'text','text':'ab'},{'type':'image','text':'private'},{'type':'text','text':'é'}]}),'ab\né')
good('canonical JSON',dict(base,return_value={'b':1,'a':2}),'{"a":2,"b":1}')
for n in [4095,4096,4097,65536]:good('scalar boundary '+str(n),dict(base,return_value='é'*n),'é'*n)
good('astral boundary',dict(base,return_value='a'*4095+'𝄞'+'closed'),'a'*4095+'𝄞'+'closed')
good('raised private',dict(base,tool_raised=True,return_value={'message':'private source text'}),error=True);good('service private',dict(base,return_value={'isError':True,'content':[{'type':'text','text':'private'}]}),error=True)
for name,e in [('indexbool',dict(base,index=False)),('extra',dict(base,x=1)),('args',dict(base,call_args={})),('raisedtype',dict(base,tool_raised=1)),('UTC',dict(base,started_utc='2026-10-22T00:00:00')),('reverse',dict(base,finished_utc='2026-10-21T00:00:00Z')),('service type',dict(base,return_value={'isError':0})),('representation cap',dict(base,return_value='a'*65537)),('serialized cap',dict(base,return_value='a'*2097151))]:
 for f in [A,B]:
  try:f(e,call)
  except(ValueError,TypeError):pass
  else:raise AssertionError(name)
 cases.append(name)
for raw in [b'{"x":0,"x":1}',b'NaN',b'1e9999',b'"\\ud800"',b'"\xff"']:
 for f in [parse,decode]:
  try:f(raw)
  except(ValueError,UnicodeError):pass
  else:raise AssertionError('strict JSON')
 cases.append('strict frame '+str(len(cases)))
for f in [A,B]:
 p=f(dict(base,return_value='𝄞'*4096),call)
 try:render(p)
 except ValueError:pass
 else:raise AssertionError('full escaped view cap')
cases.append('whole escaped view refusal')
write('results/E1002/v1/frame_qualification.json',dict(utc=now(),status='PASS',cases=cases,strict_JSON_numeric_overflow_unicode_clock_error_window_full_caps=True,no_actual_external_return=True,bindings={p:sha(p)for p in ['tools/E1002_frame_A.py','tools/E1002_frame_B.py','tools/E1002_view.py','tools/qualify_E1002_frames_OP.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py']}));print('E1002 independent exact documentary frames/windows/strictJSON/private errors/whole caps PASS.')
