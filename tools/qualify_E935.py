from pathlib import Path
import sys,copy,json,base64,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E935_io as io
from tools.E935_contract import project as A
from tools.E935_reference import project as B
from tools.E935_driver import run
for p in (R/'tools').glob('*E935*.py'):ast.parse(p.read_text('utf8'))
q=io.BASE+'/qualification';io.local(q).mkdir(parents=True,exist_ok=False)
r=io.read(io.REG);wanted=io.read(r['fixture_metadata']);call=io.read(r['tool_plan'])['calls'][0]
good=io.local(wanted['path']).read_bytes();different=io.local('results/E934/v1/owned/different.png').read_bytes();b64=base64.b64encode(good).decode();opaque='data:application/octet-stream;base64,';png='data:image/png;base64,'
def env(v):return dict(index=0,call_args=copy.deepcopy(call),started_utc='2026-10-21T00:00:00Z',finished_utc='2026-10-21T00:00:01Z',tool_raised=False,return_value=v)
cases=[];fresh=[]
def case(name,v,pred,refuse=False,modify=None,source=None,full=False):
 e=env(v)
 if modify:modify(e)
 results=[]
 for f in [A,B]:
  try:value=f(e,call,source or wanted);status='COMPLETE'
  except(ValueError,KeyError,TypeError,UnicodeError,OverflowError):value=None;status='REFUSED'
  results.append((status,value))
 assert results[0]==results[1],name;assert (results[0][0]=='REFUSED')==refuse,name
 if not refuse:assert results[0][1]['prediction_pass']is pred,name
 cases.append(dict(name=name,status=results[0][0],prediction_pass=pred))
 if full:fresh.append((name,e,pred))
 return results[0][1]
for prefix,name in [(opaque,'opaque'),(png,'PNG')]:
 case(name,dict(image_url=prefix+b64,detail='original'),True,full=True)
 case(name+'_changed',dict(image_url=prefix+base64.b64encode(different).decode()),False,full=True)
 case(name+'_missing_detail',dict(image_url=prefix+b64),True,full=True)
 case(name+'_number_detail',dict(image_url=prefix+b64,detail=17),True)
 case(name+'_different_detail',dict(image_url=prefix+b64,detail='high'),True)
for name,v in [('null',None),('array',[opaque+b64]),('str',opaque+b64),('nested',dict(structuredContent=dict(image_url=opaque+b64))),('extra',dict(image_url=opaque+b64,extra=1)),('conflicting',dict(image_url=opaque+b64,content=[dict(type='image',data=base64.b64encode(different).decode(),mimeType='image/png')])),('missing',dict(detail='original')),('number',dict(image_url=1))]:case(name,v,None,full=True)
for name,value in [('jpeg','data:image/jpeg;base64,'+b64),('upper','data:APPLICATION/OCTET-STREAM;base64,'+b64),('extra_parameter','data:application/octet-stream;charset=utf-8;base64,'+b64),('bad_coding','data:application/octet-stream;BASE64,'+b64),('whitespace',opaque+b64+' '),('noncanonical',opaque+'Zh=='),('truncated',opaque+b64[:-1]),('Unicode',opaque+'βAAA'),('empty',opaque),('badCRC',opaque+base64.b64encode(good[:-1]+bytes([good[-1]^1])).decode()),('trailing',opaque+base64.b64encode(good+b'x').decode()),('decodedcap',opaque+base64.b64encode(bytes(524289)).decode())]:case(name,dict(image_url=value),None,full=name in ['badCRC','whitespace'])
case('raised',dict(image_url=opaque+b64),None,modify=lambda e:e.update(tool_raised=True),full=True)
for name,modify in [('bool_index',lambda e:e.update(index=False)),('bad_call',lambda e:e.update(call_args={})),('nonUTC',lambda e:e.update(started_utc='2026-10-21T00:00:00')),('reverse',lambda e:e.update(finished_utc='2026-10-20T00:00:00Z')),('int_raised',lambda e:e.update(tool_raised=0)),('surrogate',lambda e:e.update(extra='\ud800')),('rawcap',lambda e:e.update(extra='x'*1048576))]:case(name,dict(image_url=opaque+b64),None,refuse=True,modify=modify,full=name not in ['surrogate','rawcap'])
for key,value in [('bytes',True),('bytes',float(wanted['bytes'])),('dimensions',[11.,7]),('SHA256','g'*64)]:
 w=copy.deepcopy(wanted);w[key]=value;case('badexpected_'+key+'_'+type(value).__name__,dict(image_url=opaque+b64),None,refuse=True,source=w)
deep=0
for _ in range(17):deep=[deep]
case('depth',deep,None,refuse=True);case('nodes',[0]*10001,None,refuse=True)
rows=[]
for i,(name,e,pred)in enumerate(fresh):
 stem=q+'/fresh_'+str(i);source=stem+'_raw.json';io.write(source,e);out=run(source,stem,stem+'_final.json','qualification');assert out['P0']=='PASS_SCOPED_PROVENANCE'and out['prediction_pass']is pred and out['all_owned_children_ended'];rows.append(dict(name=name,final=stem+'_final.json',P1=out['P1'],prediction_pass=pred))
strict=[]
for name,b in [('duplicate',b'{"index":0,"index":0}'),('nonfinite',b'{"x":NaN}'),('UTF8',b'\xff'),('surrogate',b'{"x":"\\ud800"}')]:
 source=q+'/'+name+'_raw.json';io.local(source).open('xb').write(b);stem=q+'/strict_'+name;out=run(source,stem,stem+'_final.json','qualification');assert out['P0']=='PASS_SCOPED_PROVENANCE'and out['P1']=='NOT_READY_CONTRACT';strict.append(dict(name=name,final=stem+'_final.json'))
controls=[]
for role in ['A','B']:
 for kind in ['failure','missing','deadline']:
  stem=q+'/control_'+role+'_'+kind;out=run(q+'/fresh_0_raw.json',stem,stem+'_final.json','qualification',role,kind);assert out['P0']=='PARTIAL_REQUIRED_ACTOR'and out['all_owned_children_ended'];controls.append(dict(role=role,kind=kind,final=stem+'_final.json'))
stem=q+'/control_absent';out=run(q+'/intentional_ABSENT.json',stem,stem+'_final.json','qualification');assert out['P0']=='PARTIAL_REQUIRED_RETAINED_INPUT'and not out['actors']
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',pure_cases=cases,fresh_full_driver_entries=rows,strict_raw_refusals=strict,real_actor_partial_controls=controls,missing_input_control_final=stem+'_final.json',all_owned_children_ended=True,no_actual_retained_payload_decode=True,no_new_tool_call=True,no_image_emitted=True))
print('E935 independent opaque-MIME/fullfinal/process qualification PASS; actual retained return not decoded.')
