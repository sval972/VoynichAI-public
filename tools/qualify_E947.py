from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E947_io as io
from tools.E947_contract import project as A
from tools.E947_reference import project as B
from tools.E947_driver import run
from tools.E844_io import owned,WORKER,decode
call=io.read('data/metadata/E947_tool_plan.json')['calls'][0]
author='Gasparis Schotti';title='schola steganographica';both=author+' / '+title
base=dict(index=0,call_args=call,started_utc='2026-10-21T00:00:00Z',finished_utc='2026-10-21T00:00:01Z',return_value=both,tool_raised=False);cases=[]
def trial(name,value=None,mut=None,ready=True,coverage=(True,True),pred=True,count=None):
 e=copy.deepcopy(base)
 if value is not None:e['return_value']=value
 if mut:mut(e)
 answers=[]
 for fn in [A,B]:
  try:v=fn(e,call)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):v=None
  assert(v is not None)==ready,name
  if ready:
   assert v['phrase_coverage']==list(coverage)and v['prediction_pass']is pred,name
   if count is not None:assert len(v['literal_occurrences'])==count,name
   for x in v['literal_occurrences']:assert v['window'][x['start']:x['end']]==x['literal'],name
  answers.append(v)
 assert answers[0]==answers[1],name;cases.append(name);return answers[0]
trial('exact',count=2);trial('upper',both.upper());trial('lower',both.lower());trial('mixed','gAsPaRiS sChOtTi / ScHoLa StEgAnOgRaPhIcA')
for name,gap in [('tab','\t'),('newline','\n'),('NBSP','\u00a0'),('EMSPACE','\u2003'),('control','\x1c'),('multiple',' \t\n')]:trial('whitespace_'+name,both.replace(' ',gap))
trial('reverse',title+' '+author)
trial('punctuation','['+author+'] ('+title+')')
v=trial('duplicates',both+' '+both,count=4);assert [x['phrase_index']for x in v['literal_occurrences']]==[0,1,0,1]
trial('empty','',coverage=(False,False),pred=False,count=0)
trial('error','Internal Error',coverage=(False,False),pred=False)
trial('author_only',author,coverage=(True,False),pred=False)
trial('title_only',title,coverage=(False,True),pred=False)
trial('raised','Owned error',mut=lambda e:e.update(tool_raised=True),coverage=(False,False),pred=None)
trial('blocks',{'content':[{'type':'text','text':author},{'type':'image','text':title},{'type':'text','text':title}]})
trial('ignored_image',{'content':[{'type':'text','text':author},{'type':'image','text':title}]},coverage=(True,False),pred=False)
trial('canonical',{'author':author,'title':title})
for name,value in [('longS',both.replace('schola','ſchola')),('hyphen',both.replace('steganographica','stegano-graphica')),('OCR',both.replace('steganographica','steganographlca')),('alias',both.replace('schola','scholae')),('attached_prefix',both.replace('schola','aschola')),('attached_suffix',both.replace('steganographica','steganographicaa')),('underscore',both.replace('schola','_schola')),('digit',both.replace('schola','9schola')),('missing_gap',both.replace('schola steganographica','scholasteganographica')),('zero_width',both.replace('schola steganographica','schola\u200bsteganographica'))]:trial(name,value,coverage=(True,False),pred=False)
trial('author_prefix','a'+author+' / '+title,coverage=(False,True),pred=False)
trial('author_suffix',author+'_ / '+title,coverage=(False,True),pred=False)
trial('twenty',(' '+both)*20,count=40)
trial('twentyone',(' '+author)*21,ready=False)
trial('tail_only','x'*8000+' '+both,coverage=(False,False),pred=False)
trial('cutoff',author+' '+'x'*(8000-len(author)-len(title)-2)+' '+title+'more',coverage=(True,False),pred=False)
trial('trueEOF',both)
for name,mut in [('boolindex',lambda e:e.update(index=False)),('index1',lambda e:e.update(index=1)),('wrongcall',lambda e:e.update(call_args={})),('boolflag',lambda e:e.update(tool_raised=1)),('backwards',lambda e:e.update(finished_utc='2026-10-20T00:00:00Z')),('nonUTC',lambda e:e.update(started_utc='2026-10-21T00:00:00+01:00')),('cap',lambda e:e.update(return_value='x'*(2**21))),('surrogate',lambda e:e.update(return_value='\ud800')),('nonfinite',lambda e:e.update(return_value=float('nan')))]:trial(name,mut=mut,ready=False)
root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);fresh=[]
for name,e,stage,want in [('positive',base,'LITERAL_AUTHOR_TITLE_COVERAGE_ONLY',True),('negative',{**base,'return_value':''},'LITERALS_NOT_BOTH_PRESENT',False),('refusal',{**base,'index':True},'NOT_READY_CONTRACT',None),('exception',{**base,'return_value':'Owned error','tool_raised':True},'SOURCE_TOOL_EXCEPTION',None)]:
 src=root+'/'+name+'.json';io.write(src,e);dest=root+'/'+name+'_audit.json';out=root+'/'+name+'_run';stem=root+'/'+name+'_driver'
 t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/E947_driver.py',src,out,dest],stem,20);io.write(stem+'_terminal.json',t)
 assert t['returncode']==0 and t['child_ended']and not t['timeout']
 a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P1']==stage and a['prediction_pass']is want and a['all_owned_children_ended']
 if a['projection']is not None:assert a['projection']==B(e,call)
 fresh.append(name)
partial=[]
for role in ['producer','reference']:
 for name,code,limit in [('failure','raise SystemExit(7)',5),('missing','pass',5),('deadline','import time;time.sleep(5)',.1)]:
  label=role+'_'+name;src=root+'/partial_'+label+'.json';io.write(src,base)
  def injected(command,stem,timeout):return owned([WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else owned(command,stem,timeout)
  a=run(src,root+'/partial_'+label+'_run',root+'/partial_'+label+'_audit.json',synthetic=True,owner=injected)
  assert a['P0']=='PARTIAL_REQUIRED_RETENTION_ACTOR'and a['prediction_pass']is None and len(a['processes'])==(1 if role=='producer'else 2)and a['all_owned_children_ended'];partial.append(label)
t=owned([WORKER,'-I','-S','-B','-c','print(1)'],root+'/success',5);io.write(root+'/success_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']
strict=[]
for name,b in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('badUTF8',b'\xff')]:
 try:decode(b)
 except(ValueError,UnicodeError):strict.append(name)
 else:raise AssertionError(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',owned_synthetic_only=True,network_requests=0,cases=cases,fresh_full_driver_entries=fresh,injected_real_owned_actor_partial_controls=partial,standalone_success_control=True,full_final_write_and_strict_reread_qualified=True,strict_JSON_refusals=strict,regex_vs_manual_no_source_normalization=True,no_actual_source_or_model=True))
print('E947 phrase/window/fullfinal/refusal and both-position partial qualification PASS; no query.')
