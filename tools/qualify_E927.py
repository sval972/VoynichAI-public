from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E927_io as io
from tools.E927_contract import project as A
from tools.E927_reference import project as B
from tools.E927_claims import check as C,TITLE
from tools.E927_claims_reference import check as D
from tools.E927_window_driver import run as window_run
from tools.E927_final_driver import run as final_run
from tools.prepare_E927_reading import render
from tools.E844_io import owned,WORKER,decode
call=io.read('data/metadata/E927_tool_plan.json')['calls'][0]
base=dict(index=0,call_args=call,started_utc='2026-10-20T00:00:00Z',finished_utc='2026-10-20T00:00:01Z',return_value='Owned Ω record',tool_raised=False);windows=[]
def trial(name,mut=None,ready=True,window=None):
 e=copy.deepcopy(base)
 if mut:mut(e)
 values=[]
 for fn in [A,B]:
  try:v=fn(e,call)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):v=None
  assert(v is not None)==ready,name
  if ready and window is not None:assert v['window']==window,name
  values.append(v)
 assert values[0]==values[1],name;windows.append(name)
trial('unicode',window='Owned Ω record');trial('empty',lambda e:e.update(return_value=''),window='');trial('error',lambda e:e.update(return_value='Internal Error'),window='Internal Error');trial('raised',lambda e:e.update(tool_raised=True,return_value={'type':'OwnedError'}))
trial('blocks',lambda e:e.update(return_value={'content':[{'type':'text','text':'Ω'},{'type':'image','text':'ignored'},{'type':'text','text':'B'}]}),window='Ω\nB');trial('canonical',lambda e:e.update(return_value={'z':1,'a':'Ω'}),window='{"a":"Ω","z":1}')
trial('cut',lambda e:e.update(return_value='Ω'*16001),window='Ω'*16000);trial('end',lambda e:e.update(return_value='x'*16000),window='x'*16000)
for name,mut in [('boolindex',lambda e:e.update(index=False)),('wrongindex',lambda e:e.update(index=1)),('call',lambda e:e.update(call_args={})),('flag',lambda e:e.update(tool_raised=1)),('nonUTC',lambda e:e.update(finished_utc='2026-10-20T00:00:02+01:00')),('naive',lambda e:e.update(started_utc='2026-10-20T00:00:00')),('backwards',lambda e:e.update(finished_utc='2026-10-19T00:00:00Z')),('cap',lambda e:e.update(return_value='x'*(2**21))),('surrogate',lambda e:e.update(return_value='\ud800')),('nan',lambda e:e.update(return_value=float('nan'))),('missing',lambda e:e.pop('return_value'))]:trial(name,mut,False)
text=TITLE+'\n## 5 Owned study setup\nBlack labels mean reference ink. Training partition. Binary output.'
empty=dict(kind='DOCUMENTARY_WINDOW',claims=[],observations=[],inferences=[],unknowns=[],contradictions=[],public_native_example_observed=False)
def row(field,literal,scope='SELECTED_STUDY',context='Owned study reference labels',abstraction='UNKNOWN'):
 s=text.index(literal);return dict(field=field,scope=scope,resource_context=context,literal=literal,start=s,end=s+len(literal),interpretation='Owned synthetic assertion only.',confidence='HIGH',abstraction=abstraction)
identity=row('IDENTITY',TITLE);gt=row('GT_DEFINITION','Black labels mean reference ink',abstraction='INK_PIXELS');train=row('ROLE_TRAIN','Training partition')
good={**empty,'claims':[identity,gt,train]};negative={**empty,'claims':[identity,row('OUTPUT_DEFINITION','Binary output',abstraction='OTHER')]};other=copy.deepcopy(good);other['claims'][1]['scope']='OTHER_NAMED_RESOURCE';other['claims'][2]['scope']='OTHER_NAMED_RESOURCE'
noidentity={**empty,'claims':[gt,train]};error={**empty,'kind':'ACCESS_OR_ERROR_ONLY'};claimcases=[]
def claimtest(name,c,want,secondary=None,ready=True,raised=False):
 vals=[]
 for fn in [C,D]:
  try:v=fn(c,text,raised)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):v=None
  assert(v is not None)==ready,name
  if ready:assert v['prediction_pass']is want and v['secondary_TRAIN_prediction_pass']is secondary,name
  vals.append(v)
 assert vals[0]==vals[1],name;claimcases.append(name)
claimtest('positive',good,True,True);claimtest('output_not_GT',negative,False,False);claimtest('other_resources',other,False,False);claimtest('noidentity',noidentity,None);claimtest('error_only',error,None);claimtest('raised_overrides',good,None,raised=True)
for name,mut,want,secondary in [('lowidentity',lambda c:c['claims'][0].update(confidence='MEDIUM'),None,None),('unknown_GTcontext',lambda c:c['claims'][1].update(resource_context='UNKNOWN'),False,True),('unknown_traincontext',lambda c:c['claims'][2].update(resource_context='UNKNOWN'),True,False),('unknown_abstraction',lambda c:c['claims'][1].update(abstraction='UNKNOWN'),False,True),('unresolvedGT',lambda c:c['claims'][1].update(scope='UNRESOLVED'),False,True),('GTcreation_not_definition',lambda c:c['claims'][1].update(field='GT_CREATION'),False,True),('test_not_train',lambda c:c['claims'][2].update(field='ROLE_TEST'),True,False),('wrongidentityliteral',lambda c:c['claims'][0].update(literal='Efficient',end=9),None,None)]:
 c=copy.deepcopy(good);mut(c);claimtest(name,c,want,secondary)
for name,mut in [('span',lambda c:c['claims'][0].update(start=1)),('boolspan',lambda c:c['claims'][0].update(start=False)),('duplicate',lambda c:c['claims'].append(c['claims'][0])),('oldscope',lambda c:c['claims'][0].update(scope='SELECTED_2019_RELEASE')),('contextcap',lambda c:c['claims'][1].update(resource_context='x'*1001)),('claims_cap',lambda c:c.update(claims=c['claims']*6)),('extra_key',lambda c:c.update(extra=True)),('badkind',lambda c:c.update(kind='UNKNOWN')),('error_with_claims',lambda c:c.update(kind='ACCESS_OR_ERROR_ONLY')),('quote_budget',lambda c:c['claims'].extend([row('OTHER','Black labels mean reference ink'),row('METRIC','Black labels mean reference ink'),row('GT_UNCERTAINTY','Black labels mean reference ink')]))]:
 c=copy.deepcopy(good);mut(c);claimtest(name,c,None,ready=False)
root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False);freshwindow=[];audits={}
def actor(command,stem,timeout=20):
 t=owned(command,stem,timeout);io.write(stem+'_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];return t
for name,e,stage in [('positive',{**base,'return_value':text},'WINDOW_RETAINED_PENDING_READING'),('negative',{**base,'return_value':''},'WINDOW_RETAINED_PENDING_READING'),('refusal',{**base,'index':True},'NOT_READY_CONTRACT'),('raised',{**base,'return_value':'Owned error','tool_raised':True},'SOURCE_TOOL_EXCEPTION')]:
 src=root+'/window_'+name+'.json';io.write(src,e);dest=root+'/window_'+name+'_audit.json';out=root+'/window_'+name+'_run'
 actor([WORKER,'-I','-S','-B','-X','utf8','tools/E927_window_driver.py',src,out,dest],root+'/window_'+name+'_driver');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']==stage and a['all_owned_children_ended'];assert render(a).isascii();freshwindow.append(name);audits[name]=dest
freshfinal=[]
for name,c,wa,pred,secondary,stage in [('positive',good,'positive',True,True,'EXPLICIT_SELECTED_STUDY_GT_DEFINITION'),('negative',negative,'positive',False,False,'NO_QUALIFYING_STUDY_GT_DEFINITION_IN_WINDOW'),('other',other,'positive',False,False,'NO_QUALIFYING_STUDY_GT_DEFINITION_IN_WINDOW'),('noidentity',noidentity,'positive',None,None,'NOT_READY_SOURCE_IDENTITY_OR_SECTION'),('error',error,'raised',None,None,'NOT_READY_SOURCE_IDENTITY_OR_SECTION'),('refusal',{**empty,'kind':'BAD'},'positive',None,None,'NOT_READY_CLAIM_CONTRACT'),('window_refusal',error,'refusal',None,None,'NOT_READY_WINDOW_CONTRACT')]:
 src=root+'/claims_'+name+'.json';io.write(src,c);dest=root+'/final_'+name+'.json';out=root+'/final_'+name+'_run'
 actor([WORKER,'-I','-S','-B','-X','utf8','tools/E927_final_driver.py',audits[wa],src,out,dest],root+'/final_'+name+'_driver');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']==stage and a['prediction_pass']is pred and a['secondary_TRAIN_prediction_pass']is secondary and a['all_owned_children_ended'];freshfinal.append(name)
controls=[]
for phase in ['window','claims']:
 for name,code,limit in [('failure','raise SystemExit(7)',5),('missing','pass',5),('deadline','import time;time.sleep(5)',.1)]:
  def injected(command,stem,timeout):return owned([WORKER,'-I','-S','-B','-c',code],stem,limit)
  out=root+'/control_'+phase+'_'+name;dest=out+'_audit.json'
  if phase=='window':a=window_run(root+'/window_positive.json',out,dest,synthetic=True,owner=injected)
  else:a=final_run(audits['positive'],root+'/claims_positive.json',out,dest,synthetic=True,owner=injected)
  assert a['P0']=='PARTIAL_REQUIRED_RETENTION_ACTOR'and a['all_owned_children_ended']and len(a['actors'])==1 and not io.local(a['actors'][0]['result']).exists();controls.append(phase+'/'+name)
actor([WORKER,'-I','-S','-B','-c','pass'],root+'/standalone_success',5)
strict=[]
for name,b in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('badUTF8',b'\xff')]:
 try:decode(b)
 except(ValueError,UnicodeError):strict.append(name)
 else:raise AssertionError(name)
from tools.E927_named_section_checks import qualify
extra=qualify(root,call,actor,empty)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',owned_only=True,network_requests=0,window_cases=windows,claim_cases=claimcases,fresh_window_driver_entries=freshwindow,fresh_complete_final_entries=freshfinal,real_partial_controls=controls,standalone_success=True,strict_JSON_refusals=strict,full_final_write_strict_reread=True,no_actual_source_native_or_model=True,**extra))
print('E927 owned window/scopedclaims/full-window-and-final-entry/partial/process qualification PASS.')
