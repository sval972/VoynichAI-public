from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E985_io as io
from tools.E985_window_A import inspect_problem as A,window as WA
from tools.E985_window_B import inspect_problem as B,window as WB
from tools.E985_qualification_helpers import problem,inputs,fresh
from tools.E985_documentary_qualification import qualify as documentary
from tools.E985_driver import run
from tools.E985_runtime import qualify as runtime
from tools.E918_controller import pack
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[];selection=[]
texts=['','No target','Casebook','casebook','CASEBOOK','Casebooks and casebookish CASEBOOKS','casebookCasebookCASEBOOK','é🙂'*300+'Casebook'+('tail\r\n'*1000)]
texts+=['x'*n+'Casebook'+'y'*5000 for n in [0,511,512,513,4095,4096,4097]]
texts+=['Casebook'+'z'*(n-8)for n in [4095,4096,4097]]
for i,text in enumerate(texts):
 a,v=WA(text);b,w=WB(text);assert a==b and v==w
 if v is not None:assert v==text[a['start_scalar']:a['end_scalar']]and len(v)<=4096
 selection.append(i)
def test(name,text='Owned Casebook source.\n',want=True,bad=False,edit=None):
 folder=root+'/case_'+str(len(cases)).zfill(3);p=problem(folder,text)
 if edit:edit(p)
 result=[]
 for role,fn in [('A',A),('B',B)]:
  try:result.append(fn(copy.deepcopy(p),folder+'/'+role+'_diagnostics.json'))
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,OSError):result.append(None)
 assert result[0]==result[1],name
 if bad:assert result[0]is None,name
 else:
  assert result[0]is not None and result[0]['prediction_pass']is want,name
  assert 'Owned Casebook source.'not in __import__('json').dumps(result[0]),name
 cases.append(dict(name=name,expected='REFUSED'if bad else want));return result[0]
test('ready');test('no locator','Owned unrelated document.',False);test('empty','',False);test('Unicode','é🙂Casebooké🙂');test('CRLF','Casebook\r\nline\r\n');test('CR','Casebook\rline\r');test('LF','Casebook\nline\n');test('BOM','\ufeffCasebook');test('all byte scalar bound','é'*32768,False);test('badUTF8',b'\xff',bad=True);test('bytecap',b'x'*65537,bad=True);test('scalarcap','x'*32769,bad=True)
for name,edit in [('extra',lambda p:p.update(extra=True)),('wrong version',lambda p:p.update(version='wrong')),('variant rescue',lambda p:p.update(locator_variants=['Casebook','casebook','CASEBOOK','casebooks'])),('changed before',lambda p:p.update(before_locator_scalars=513)),('changed window',lambda p:p.update(window_scalars=4097)),('bool window',lambda p:p.update(window_scalars=True)),('wrong raw root',lambda p:p.update(actual_local_only_root='data/raw/elsewhere')),('execution flag',lambda p:p.update(no_request_execution_or_link_follow=False)),('wrong bytes',lambda p:p['source'].update(bytes=1)),('bool bytes',lambda p:p['source'].update(bytes=True)),('wrong SHA',lambda p:p['source'].update(sha256='0'*64)),('wrong Git',lambda p:p['source'].update(git_blob_sha1='0'*40)),('source extra',lambda p:p['source'].update(extra=1))]:test(name,bad=True,edit=edit)
doc=documentary();rt=runtime();flows=[]
for kind,want in [('positive',True),('negative',False),('refusal',None),('nonpass',None)]:
 folder=root+'/full_'+kind;c,src,out,dest=inputs(folder,kind);fresh(c,folder+'/entry');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];flows.append(kind)
partial=[]
for role in ['producer','reference']:
 for kind,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  folder=root+'/partial_'+role+'_'+kind;c,src,out,dest=inputs(folder)
  def owner(command,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else io.owned(command,stem,timeout)
  a=run(src,out,dest,True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partial.append(role+'_'+kind)
strict=[]
for raw in [b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":"\\ud800"}',b'\xff']:
 try:io.decode(raw)
 except(ValueError,UnicodeError):strict.append(True)
 else:raise AssertionError('strict JSON')
try:pack([('x',1),('x',2)])
except ValueError:duplicate=True
else:raise AssertionError('duplicate final')
t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E985_worker.py','producer',root+'/full_positive/source.json',root+'/standalone.json'],root+'/standalone',20);io.write(root+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended']and io.read(root+'/standalone.json')['projection']['prediction_pass']is True
io.write(io.BASE+'/qualification.json',dict(status='PASS',window_selection_cases=selection,frame_cases=cases,documentary_closure_qualification=doc,runtime_qualification=rt,fresh_full_outer_flows=flows,real_both_position_partial_controls=partial,strict_JSON_refusals=strict,duplicate_final_refused=duplicate,standalone_success=True,owned_only=True,actual_source_not_UTF8_inspected=True,all_owned_children_ended=True))
print('E985 independent local frame/window and source-absent/documentary closure tests PASS; actual source not UTF8-inspected.')
