from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E917_io as io
from tools.E917_contract import project as A
from tools.E917_reference import project as B
from tools.E917_claims import check as C
from tools.E917_claims_reference import check as D
from tools.E844_io import owned,WORKER
call=io.read('data/metadata/E917_tool_plan.json')['calls'][0]
base=dict(index=0,call_args=call,started_utc='2026-10-20T00:00:00Z',finished_utc='2026-10-20T00:00:01Z',return_value='Owned Ω record',tool_raised=False)
cases=[]
def trial(name,mut=None,ready=True,window=None):
 e=copy.deepcopy(base)
 if mut:mut(e)
 out=[]
 for fn in [A,B]:
  try:v=fn(e,call)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):v=None
  assert(v is not None)==ready,name
  if ready and window is not None:assert v['window']==window,name
  out.append(v)
 assert out[0]==out[1],name
 cases.append(name);return out[0]
trial('unicode',window='Owned Ω record')
trial('empty',lambda e:e.update(return_value=''),window='')
trial('normal_error',lambda e:e.update(return_value='Internal Error'),window='Internal Error')
trial('raised',lambda e:e.update(tool_raised=True,return_value={'type':'OwnedError'}))
trial('blocks',lambda e:e.update(return_value={'content':[{'type':'text','text':'Ω'},{'type':'image','text':'ignored'},{'type':'text','text':'B'}]}),window='Ω\nB')
trial('canonical',lambda e:e.update(return_value={'z':1,'a':'Ω'}),window='{"a":"Ω","z":1}')
trial('scalar_cut',lambda e:e.update(return_value='Ω'*8001),window='Ω'*8000)
trial('exact_end',lambda e:e.update(return_value='x'*8000),window='x'*8000)
for name,mut in [('bool_index',lambda e:e.update(index=False)),('wrong_index',lambda e:e.update(index=1)),('wrong_call',lambda e:e.update(call_args={})),
 ('boolflag',lambda e:e.update(tool_raised=1)),('nonUTC',lambda e:e.update(finished_utc='2026-10-20T00:00:02+01:00')),('naive',lambda e:e.update(started_utc='2026-10-20T00:00:00')),
 ('backwards',lambda e:e.update(finished_utc='2026-10-19T00:00:00Z')),('cap',lambda e:e.update(return_value='x'*(2**21))),('surrogate',lambda e:e.update(return_value='\ud800')),
 ('nan',lambda e:e.update(return_value=float('nan'))),('missing_return',lambda e:e.pop('return_value'))]:trial(name,mut,False)
text='Owned title\nDOI: 10.1234/owned'
good=dict(kind='DOCUMENTARY_WINDOW',claims=[dict(field='TITLE',quote='Owned title',start=0,end=11,value='Owned title',confidence='HIGH',reason='Owned explicit title'),
 dict(field='DOI',quote='DOI: 10.1234/owned',start=12,end=len(text),value='10.1234/owned',confidence='HIGH',reason='Owned DOI')],unknown_fields=['AUTHOR','YEAR','VERSION','ROUTE'])
negative=dict(kind='DOCUMENTARY_WINDOW',claims=[],unknown_fields=['TITLE','DOI','AUTHOR','YEAR','VERSION','ROUTE'])
error={**negative,'kind':'ACCESS_OR_ERROR_ONLY'};cc=[]
def claims(name,record,want,ready=True,raised=False):
 out=[]
 for fn in [C,D]:
  try:v=fn(record,text,raised)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):v=None
  assert(v is not None)==ready,name
  if ready:assert v['prediction_pass']is want,name
  out.append(v)
 assert out[0]==out[1],name;cc.append(name)
claims('positive',good,True);claims('negative',negative,False);claims('error',error,None);claims('raised',good,None,raised=True)
low=copy.deepcopy(good);low['claims'][1]['confidence']='MEDIUM';claims('low_DOI',low,False)
for name,mut in [('duplicate',lambda c:c['claims'].append(copy.deepcopy(c['claims'][0]))),('wrong_span',lambda c:c['claims'][0].update(start=1)),('bool_span',lambda c:c['claims'][0].update(start=False)),
 ('quote_mismatch',lambda c:c['claims'][0].update(quote='Other title')),('value_mismatch',lambda c:c['claims'][0].update(value='Absent')),
 ('unknown_conflict',lambda c:c['unknown_fields'].append('TITLE')),('missing_status',lambda c:c['unknown_fields'].remove('AUTHOR')),('bad_kind',lambda c:c.update(kind='UNKNOWN')),
 ('cap',lambda c:c.update(claims=c['claims']*11))]:
 x=copy.deepcopy(good);mut(x);claims(name,x,None,False)
root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False);fresh=[]
for name,e,status in [('good',base,'COMPLETE'),('empty',{**base,'return_value':''},'COMPLETE'),('refusal',{**base,'index':True},'NOT_READY_CONTRACT')]:
 src=root+'/'+name+'.json';io.write(src,e)
 for role in ['producer','reference']:
  dest=root+'/'+name+'_'+role+'.json';s=owned([WORKER,'-I','-S','-B','-X','utf8','tools/E917_worker.py',role,src,dest],root+'/'+name+'_'+role,20)
  io.write(root+'/'+name+'_'+role+'_terminal.json',s);assert s['returncode']==0 and s['child_ended']and not s['timeout']and io.read(dest)['status']==status;fresh.append(role+'/'+name)
wf=root+'/claim_window.json';io.write(wf,dict(window=text,tool_raised=False));cf=[]
for name,c,want in [('positive',good,True),('negative',negative,False),('error',error,None)]:
 src=root+'/claims_'+name+'.json';io.write(src,c)
 for role in ['producer','reference']:
  dest=root+'/claims_'+name+'_'+role+'.json';s=owned([WORKER,'-I','-S','-B','-X','utf8','tools/E917_claim_worker.py',role,src,wf,dest],root+'/claims_'+name+'_'+role,20)
  io.write(root+'/claims_'+name+'_'+role+'_terminal.json',s);assert s['returncode']==0 and s['child_ended']and not s['timeout']and io.read(dest)['result']['prediction_pass']is want;cf.append(role+'/'+name)
controls=[]
for name,code,limit in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',.1)]:
 s=owned([WORKER,'-I','-S','-B','-c',code],root+'/control_'+name,limit);io.write(root+'/control_'+name+'_terminal.json',s)
 assert s['child_ended']and s['timeout']==(name=='timeout')and(s['returncode']==0)==(name=='success');controls.append(name)
io.write(io.BASE+'/qualification.json',dict(status='PASS',cases=cases,claim_cases=cc,fresh_entry_cases=fresh,fresh_claim_entries=cf,
 owned_controls=controls,owned_synthetic_only=True,network_requests=0,complete_refusal_and_positive_negative_entries_qualified=True))
print('E917 wrapper/window and claim-span known-answer/fresh/process controls PASS; no record accessed.')
